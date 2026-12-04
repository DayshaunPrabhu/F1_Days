from django.contrib import admin
from .models import KartingBooking, TShirtOrder, UserProfile


@admin.register(KartingBooking)
class KartingBookingAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "location", "booking_date", "booking_time", "participants", "status")
    list_filter = ("status", "booking_date", "location")
    search_fields = ("name", "email", "location", "user__username")


@admin.register(TShirtOrder)
class TShirtOrderAdmin(admin.ModelAdmin):
    list_display = ("team", "size", "quantity", "unit_price", "status", "user", "created_at")
    list_filter = ("team", "size", "status")
    search_fields = ("user__username", "delivery_address")


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "updated_at")
    search_fields = ("user__username", "user__email", "user__first_name", "user__last_name")
