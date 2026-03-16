from django.contrib import admin

from .models import Gig


@admin.register(Gig)
class GigAdmin(admin.ModelAdmin):
	list_display = ("title", "owner", "category", "price_per_hour", "apk_url", "is_active", "is_booked", "created_at")
	list_filter = ("category", "is_active", "is_booked", "created_at")
	search_fields = ("title", "owner__username", "description", "skill_tags", "project_url", "apk_url", "demo_url")

# Register your models here.
