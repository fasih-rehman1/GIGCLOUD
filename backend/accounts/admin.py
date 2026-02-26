"""
accounts app – admin.py
==================================
Django Admin registration for: CMUser, UserProfile, PasswordResetToken
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import CMUser, UserProfile, PasswordResetToken


# ---------------------------------------------------------------------------
# UserProfile — Inline (shown inside CMUser admin)
# ---------------------------------------------------------------------------

class UserProfileInline(admin.StackedInline):
    model               = UserProfile
    can_delete          = False
    verbose_name_plural = 'Profile'
    extra               = 0
    fields = [
        'phone', 'job_title', 'department',
        'avatar', 'timezone', 'language',
        'receive_emails', 'notes',
    ]


# ---------------------------------------------------------------------------
# CMUser Admin
# ---------------------------------------------------------------------------

@admin.register(CMUser)
class CMUserAdmin(UserAdmin):
    inlines = [UserProfileInline]

    # ── List view columns ──────────────────────────────────────────────
    list_display = [
        'username', 'email', 'full_name',
        'cm_role_badge', 'is_active', 'is_staff',
        'registered_by', 'date_joined',
    ]
    list_filter  = ['cm_role', 'is_active', 'is_staff', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering     = ['username']
    list_per_page = 25

    # ── Detail view fields ─────────────────────────────────────────────
    fieldsets = (
        ('Login Info', {
            'fields': ('username', 'password')
        }),
        ('Personal Info', {
            'fields': ('first_name', 'last_name', 'email')
        }),
        ('CM Role & Registration', {
            'fields': ('cm_role', 'registered_by')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',),
        }),
        ('Important Dates', {
            'fields': ('date_joined', 'last_login_at'),
            'classes': ('collapse',),
        }),
    )

    # ── Add user form fields ───────────────────────────────────────────
    add_fieldsets = (
        ('Create New User', {
            'classes': ('wide',),
            'fields': (
                'username', 'email',
                'first_name', 'last_name',
                'cm_role', 'registered_by',
                'password1', 'password2',
            ),
        }),
    )

    readonly_fields = ['date_joined', 'last_login_at']

    # ── Custom column: colored role badge ─────────────────────────────
    @admin.display(description='CM Role')
    def cm_role_badge(self, obj):
        colors = {
            'CM_Management':     '#c0392b',   # red
            'CM_Coders':         '#8e44ad',   # purple
            'CM_Administrators': '#1a5276',   # dark blue
            'Client_Admin':      '#1e8449',   # green
            'Project_Admin':     '#d68910',   # orange
            'Group_Lead':        '#2e86c1',   # blue
            'Group_Member':      '#717d7e',   # grey
        }
        color = colors.get(obj.cm_role, '#333')
        return format_html(
            '<span style="background:{};color:#fff;padding:3px 8px;'
            'border-radius:4px;font-size:11px;font-weight:bold;">{}</span>',
            color,
            obj.get_cm_role_display(),
        )


# ---------------------------------------------------------------------------
# UserProfile Admin (standalone — for direct access)
# ---------------------------------------------------------------------------

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display  = ['user', 'job_title', 'department', 'phone', 'timezone', 'receive_emails']
    search_fields = ['user__username', 'user__email', 'job_title', 'department']
    list_filter   = ['timezone', 'receive_emails']
    list_per_page = 25

    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Contact & Role', {
            'fields': ('phone', 'job_title', 'department')
        }),
        ('Preferences', {
            'fields': ('avatar', 'timezone', 'language', 'receive_emails')
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ('collapse',),
        }),
    )


# ---------------------------------------------------------------------------
# PasswordResetToken Admin
# ---------------------------------------------------------------------------

@admin.register(PasswordResetToken)
class PasswordResetTokenAdmin(admin.ModelAdmin):
    list_display  = ['user', 'token_short', 'created_at', 'expires_at', 'is_used', 'is_valid_display']
    list_filter   = ['is_used', 'created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['token', 'created_at', 'used_at']
    list_per_page = 25

    fieldsets = (
        ('Token Info', {
            'fields': ('user', 'token', 'expires_at')
        }),
        ('Status', {
            'fields': ('is_used', 'used_at', 'created_at')
        }),
    )

    @admin.display(description='Token')
    def token_short(self, obj):
        """Show only first 8 chars of token for security."""
        return f"{obj.token[:8]}..."

    @admin.display(description='Valid?', boolean=True)
    def is_valid_display(self, obj):
        return obj.is_valid