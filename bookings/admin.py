from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
	list_display = ("gig", "client", "freelancer", "status", "proposed_rate", "final_rate", "created_at")
	list_filter = ("status", "created_at")
	search_fields = ("gig__title", "client__username", "freelancer__username")

# Register your models here.
