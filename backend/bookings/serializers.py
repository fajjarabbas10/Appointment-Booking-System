from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Service, Availability, Booking, BlockedTime


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = '__all__'


class AvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Availability
        fields = '__all__'


class BookingSerializer(serializers.ModelSerializer):
    customer = UserSerializer(read_only=True)
    service = ServiceSerializer(read_only=True)
    service_id = serializers.PrimaryKeyRelatedField(
        queryset=Service.objects.filter(active=True),
        source='service',
        write_only=True
    )

    class Meta:
        model = Booking
        fields = [
            'id', 'customer', 'service', 'service_id', 'appointment_date',
            'duration', 'status', 'notes', 'payment_status', 'created_at'
        ]
        read_only_fields = ['customer', 'status', 'payment_status']


class BlockedTimeSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlockedTime
        fields = '__all__'
