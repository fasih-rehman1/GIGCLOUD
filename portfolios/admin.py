from django.contrib import admin

from .models import FreelancerProfile


@admin.register(FreelancerProfile)
class FreelancerProfileAdmin(admin.ModelAdmin):
	list_display = ("full_name", "user", "location", "hourly_rate", "updated_at")
	search_fields = ("full_name", "user__username", "skills_summary", "location")
	list_filter = ("location", "updated_at")

# Register your models here.
