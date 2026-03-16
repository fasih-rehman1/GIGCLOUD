from django.contrib import admin

from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
	list_display = ("gig", "reviewer", "reviewed_user", "rating", "created_at")
	search_fields = ("gig__title", "reviewer__username", "reviewed_user__username", "comment")
	list_filter = ("rating", "created_at")

# Register your models here.
