# Appointment Booking System

A comprehensive appointment booking system for clinics, salons, coaches, and consultants with calendar integration, email/SMS reminders, and payment processing.

## Features

- ✅ Booking calendar with availability management
- ✅ Email/SMS reminders
- ✅ Admin dashboard
- ✅ Payment before booking (Stripe integration)
- ✅ Google Calendar integration
- ✅ Multi-service support
- ✅ Customer management
- ✅ Booking history and analytics

## Tech Stack

- **Frontend**: React + TypeScript
- **Backend**: Django + Django REST Framework
- **Database**: PostgreSQL / MySQL
- **Payment**: Stripe
- **Calendar**: Google Calendar API
- **Notifications**: Email (SMTP) / SMS (Twilio)

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- PostgreSQL 14+
- Stripe account
- Google Cloud account (for Calendar API)

### Setup

1. Backend setup:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

2. Frontend setup:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## Environment Variables

```env
DATABASE_URL=postgresql://user:password@localhost:5432/appointments
SECRET_KEY=your-django-secret-key
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
GOOGLE_CALENDAR_CLIENT_ID=your-google-client-id
GOOGLE_CALENDAR_CLIENT_SECRET=your-google-client-secret
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USER=your-email@gmail.com
EMAIL_PASS=your-app-password
TWILIO_ACCOUNT_SID=your-twilio-sid
TWILIO_AUTH_TOKEN=your-twilio-token
TWILIO_PHONE_NUMBER=your-twilio-number
```

## API Endpoints

- `/api/auth/` - Authentication
- `/api/services/` - Service management
- `/api/bookings/` - Booking operations
- `/api/availability/` - Availability management
- `/api/payments/` - Payment processing
