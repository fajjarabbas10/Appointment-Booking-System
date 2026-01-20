from django.contrib import admin
from .models import Service, Availability, Booking, BlockedTime


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'duration', 'price', 'active']
    list_filter = ['active']
    search_fields = ['name']


@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ['day_of_week', 'start_time', 'end_time', 'service']
    list_filter = ['day_of_week']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['customer', 'service', 'appointment_date', 'status', 'payment_status']
    list_filter = ['status', 'payment_status', 'appointment_date']
    search_fields = ['customer__username', 'service__name']
    date_hierarchy = 'appointment_date'


@admin.register(BlockedTime)
class BlockedTimeAdmin(admin.ModelAdmin):
    list_display = ['start_time', 'end_time', 'reason']
    list_filter = ['start_time']
