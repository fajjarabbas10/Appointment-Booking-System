from django.core.mail import send_mail
from django.conf import settings
from twilio.rest import Client
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from datetime import timedelta
from .models import Booking
import os


def send_booking_confirmation_email(booking):
    subject = f'Booking Confirmation - {booking.service.name}'
    message = f'''
    Hello {booking.customer.first_name or booking.customer.username},

    Your booking has been confirmed!

    Service: {booking.service.name}
    Date: {booking.appointment_date.strftime("%Y-%m-%d %H:%M")}
    Duration: {booking.duration} minutes
    Price: ${booking.service.price}

    Thank you for your booking!
    '''
    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [booking.customer.email],
        fail_silently=False,
    )


def send_booking_reminder(booking):
    # Email reminder
    subject = f'Reminder: Your appointment tomorrow - {booking.service.name}'
    message = f'''
    Hello {booking.customer.first_name or booking.customer.username},

    This is a reminder that you have an appointment tomorrow:

    Service: {booking.service.name}
    Date: {booking.appointment_date.strftime("%Y-%m-%d %H:%M")}
    Duration: {booking.duration} minutes

    See you tomorrow!
    '''
    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [booking.customer.email],
        fail_silently=False,
    )

    # SMS reminder (if Twilio is configured)
    if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN:
        try:
            client = Client(
                settings.TWILIO_ACCOUNT_SID,
                settings.TWILIO_AUTH_TOKEN
            )
            message = client.messages.create(
                body=f"Reminder: You have an appointment tomorrow at {booking.appointment_date.strftime('%H:%M')}",
                from_=settings.TWILIO_PHONE_NUMBER,
                to=booking.customer.profile.phone_number  # Assuming phone number in profile
            )
        except Exception as e:
            print(f"Failed to send SMS: {e}")


def create_google_calendar_event(booking):
    # This is a simplified version - in production, you'd need proper OAuth flow
    # and store credentials securely
    credentials_path = os.getenv('GOOGLE_CREDENTIALS_PATH')
    if not credentials_path:
        raise Exception("Google credentials not configured")

    creds = Credentials.from_authorized_user_file(credentials_path)
    service = build('calendar', 'v3', credentials=creds)

    event = {
        'summary': f'{booking.service.name} - {booking.customer.username}',
        'description': f'Appointment booking for {booking.service.name}',
        'start': {
            'dateTime': booking.appointment_date.isoformat(),
            'timeZone': 'UTC',
        },
        'end': {
            'dateTime': (booking.appointment_date + timedelta(minutes=booking.duration)).isoformat(),
            'timeZone': 'UTC',
        },
    }

    event = service.events().insert(calendarId='primary', body=event).execute()
    return event.get('id')
