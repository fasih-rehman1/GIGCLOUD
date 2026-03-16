from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
	list_display = ("username", "email", "role", "is_verified", "is_staff", "is_active")
	list_filter = ("role", "is_verified", "is_staff", "is_active")
	search_fields = ("username", "email", "first_name", "last_name")
	fieldsets = UserAdmin.fieldsets + (
		("GigCloud", {"fields": ("role", "is_verified", "phone_number")}),
	)

# Register your models here.
