from django.contrib import admin
from .models import (
    Member, Trainer, GymClass, Enrollment, 
    Attendance, Payment, Announcement, Contact
)

@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'email', 'phone', 'membership_type', 'is_active']
    list_filter = ['membership_type', 'is_active', 'gender']
    search_fields = ['first_name', 'last_name', 'email', 'phone']

@admin.register(Trainer)
class TrainerAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'email', 'specialization', 'is_available', 'is_active']
    list_filter = ['specialization', 'is_available', 'is_active']
    search_fields = ['first_name', 'last_name', 'email', 'specialization']

@admin.register(GymClass)
class GymClassAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'trainer', 'day_of_week', 'start_time', 'is_active']
    list_filter = ['category', 'day_of_week', 'is_active']
    search_fields = ['name', 'description']

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['member', 'gym_class', 'status', 'enrollment_date']
    list_filter = ['status', 'enrollment_date']

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['member', 'date', 'check_in_time', 'check_out_time']
    list_filter = ['date']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['member', 'amount', 'payment_type', 'payment_method', 'status', 'payment_date']
    list_filter = ['status', 'payment_type', 'payment_method']

@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_active', 'publish_date']
    list_filter = ['is_active']

@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'is_resolved', 'created_at']
    list_filter = ['is_resolved']
