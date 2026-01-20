from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.utils import timezone
from datetime import datetime, timedelta
import stripe
from django.conf import settings
from .models import Service, Availability, Booking, BlockedTime
from .serializers import (
    ServiceSerializer, AvailabilitySerializer, BookingSerializer,
    BlockedTimeSerializer
)
from .services import (
    send_booking_confirmation_email,
    send_booking_reminder,
    create_google_calendar_event,
)

stripe.api_key = settings.STRIPE_SECRET_KEY


class ServiceViewSet(viewsets.ModelViewSet):
    queryset = Service.objects.filter(active=True)
    serializer_class = ServiceSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'destroy']:
            return [IsAdminUser()]
        return [IsAuthenticated()]


class AvailabilityViewSet(viewsets.ModelViewSet):
    queryset = Availability.objects.all()
    serializer_class = AvailabilitySerializer
    permission_classes = [IsAdminUser]


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Booking.objects.all()
        return Booking.objects.filter(customer=user)

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)

    @action(detail=False, methods=['get'])
    def available_slots(self, request):
        service_id = request.query_params.get('service_id')
        date = request.query_params.get('date')

        if not service_id or not date:
            return Response(
                {'error': 'service_id and date are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            service = Service.objects.get(id=service_id, active=True)
            target_date = datetime.strptime(date, '%Y-%m-%d').date()
            day_of_week = target_date.weekday()

            # Get availability for this day
            availabilities = Availability.objects.filter(
                day_of_week=day_of_week,
                service=service
            )

            # Get existing bookings and blocked times
            start_of_day = timezone.make_aware(
                datetime.combine(target_date, datetime.min.time())
            )
            end_of_day = start_of_day + timedelta(days=1)

            existing_bookings = Booking.objects.filter(
                appointment_date__gte=start_of_day,
                appointment_date__lt=end_of_day,
                status__in=['pending', 'confirmed']
            )

            blocked_times = BlockedTime.objects.filter(
                start_time__lt=end_of_day,
                end_time__gt=start_of_day
            )

            # Generate available slots
            slots = []
            for availability in availabilities:
                current_time = datetime.combine(target_date, availability.start_time)
                end_time = datetime.combine(target_date, availability.end_time)

                while current_time + timedelta(minutes=service.duration) <= end_time:
                    slot_start = timezone.make_aware(current_time)
                    slot_end = slot_start + timedelta(minutes=service.duration)

                    # Check if slot is available
                    is_available = True
                    for booking in existing_bookings:
                        booking_end = booking.appointment_date + timedelta(
                            minutes=booking.duration
                        )
                        if not (slot_end <= booking.appointment_date or
                                slot_start >= booking_end):
                            is_available = False
                            break

                    for blocked in blocked_times:
                        if not (slot_end <= blocked.start_time or
                                slot_start >= blocked.end_time):
                            is_available = False
                            break

                    if is_available and slot_start > timezone.now():
                        slots.append(slot_start.isoformat())

                    current_time += timedelta(minutes=30)  # 30-minute intervals

            return Response({'slots': slots})

        except Service.DoesNotExist:
            return Response(
                {'error': 'Service not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'])
    def create_payment_intent(self, request, pk=None):
        booking = self.get_object()

        if booking.payment_status == 'paid':
            return Response(
                {'error': 'Booking already paid'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            intent = stripe.PaymentIntent.create(
                amount=int(booking.service.price * 100),
                currency='usd',
                metadata={'booking_id': booking.id},
            )

            booking.payment_intent_id = intent.id
            booking.save()

            return Response({'client_secret': intent.client_secret})

        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=True, methods=['post'])
    def confirm_payment(self, request, pk=None):
        booking = self.get_object()

        try:
            intent = stripe.PaymentIntent.retrieve(booking.payment_intent_id)

            if intent.status == 'succeeded':
                booking.payment_status = 'paid'
                booking.status = 'confirmed'
                booking.save()

                # Send confirmation email
                send_booking_confirmation_email(booking)

                # Create Google Calendar event
                try:
                    event_id = create_google_calendar_event(booking)
                    booking.google_calendar_event_id = event_id
                    booking.save()
                except Exception as e:
                    print(f"Failed to create calendar event: {e}")

                return Response({'status': 'confirmed'})

            return Response(
                {'error': 'Payment not completed'},
                status=status.HTTP_400_BAD_REQUEST
            )

        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class BlockedTimeViewSet(viewsets.ModelViewSet):
    queryset = BlockedTime.objects.all()
    serializer_class = BlockedTimeSerializer
    permission_classes = [IsAdminUser]
