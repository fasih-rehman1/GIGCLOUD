
"""
accounts app
======================
Models: CMUser, UserProfile, PasswordResetToken
"""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


# ---------------------------------------------------------------------------
# Custom Manager
# ---------------------------------------------------------------------------

class CMUserManager(BaseUserManager):
    """
    Users CANNOT self-register.
    Only admins create users via create_user().
    """

    def create_user(self, username, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required.")
        if not username:
            raise ValueError("Username is required.")
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra_fields):
        extra_fields.setdefault('cm_role', 'CM_Management')
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(username, email, password, **extra_fields)


# ---------------------------------------------------------------------------
# CMUser – Core User Model
# ---------------------------------------------------------------------------

class CMUser(AbstractBaseUser, PermissionsMixin):
    """
    Central user model for all CM Hub modules.

    Role hierarchy (top → bottom):
        CM_Management      → Highest — can create Orgs, Projects, assign CM_Admins
        CM_Coders          → Can create Orgs and Projects
        CM_Administrators  → Manage Clients and Projects under CM_Management
        Client_Admin       → Manage users within their Client
        Project_Admin      → Manage users within their Project
        Group_Lead         → Lead of a Group inside a Project
        Group_Member       → Regular participant

    Registration Rules:
        - Users CANNOT self-register
        - CM_Administrators, Client_Admins, and Project_Admins can register users
        - Each user tracks who registered them (registered_by)
    """

    CM_ROLE_CHOICES = [
        ('CM_Management',     'CM Management'),
        ('CM_Coders',         'CM Coders'),
        ('CM_Administrators', 'CM Administrators'),
        ('Client_Admin',      'Client Admin'),
        ('Project_Admin',     'Project Admin'),
        ('Group_Lead',        'Group Lead'),
        ('Group_Member',      'Group Member'),
    ]

    # ── Identity ──────────────────────────────────────────────────────────
    username        = models.CharField(max_length=150, unique=True)
    email           = models.EmailField(unique=True)
    first_name      = models.CharField(max_length=100, blank=True)
    last_name       = models.CharField(max_length=100, blank=True)

    # ── CM Role ───────────────────────────────────────────────────────────
    cm_role         = models.CharField(
        max_length=30,
        choices=CM_ROLE_CHOICES,
        default='Group_Member',
        db_index=True,
    )

    # ── Registration Tracking ─────────────────────────────────────────────
    registered_by   = models.ForeignKey(
        'self',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='registered_users',
        help_text="Admin who created this user account.",
    )

    # ── Django required flags ─────────────────────────────────────────────
    is_active       = models.BooleanField(default=True)
    is_staff        = models.BooleanField(default=False)   

    # ── Timestamps ────────────────────────────────────────────────────────
    date_joined     = models.DateTimeField(default=timezone.now)
    last_login_at   = models.DateTimeField(null=True, blank=True)
    updated_at      = models.DateTimeField(auto_now=True)

    objects = CMUserManager()

    USERNAME_FIELD  = 'username'
    REQUIRED_FIELDS = ['email']

    class Meta:
        verbose_name        = 'CM User'
        verbose_name_plural = 'CM Users'
        ordering            = ['username']

    def __str__(self):
        return f"{self.username} [{self.cm_role}]"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    # ── Role helpers ──────────────────────────────────────────────────────
    @property
    def is_cm_management(self):
        return self.cm_role == 'CM_Management'

    @property
    def is_cm_coder(self):
        return self.cm_role == 'CM_Coders'

    @property
    def is_cm_admin(self):
        return self.cm_role == 'CM_Administrators'

    @property
    def can_create_org(self):
        """Only CM_Management and CM_Coders can create Organizations."""
        return self.cm_role in ('CM_Management', 'CM_Coders')

    @property
    def can_register_users(self):
        """CM_Administrators, Client_Admins, and Project_Admins can register users."""
        return self.cm_role in (
            'CM_Management', 'CM_Coders',
            'CM_Administrators', 'Client_Admin', 'Project_Admin',
        )


# ---------------------------------------------------------------------------
# UserProfile – Extended info (optional per-user settings)
# ---------------------------------------------------------------------------

class UserProfile(models.Model):
    """
    Extra profile information for a CMUser.
    One-to-one with CMUser.
    """
    user            = models.OneToOneField(CMUser, on_delete=models.CASCADE, related_name='profile')
    phone           = models.CharField(max_length=30, blank=True)
    job_title       = models.CharField(max_length=150, blank=True)
    department      = models.CharField(max_length=150, blank=True)
    avatar          = models.ImageField(upload_to='avatars/', null=True, blank=True)
    timezone        = models.CharField(max_length=60, default='UTC')
    language        = models.CharField(max_length=10, default='en')
    receive_emails  = models.BooleanField(default=True)
    notes           = models.TextField(blank=True)
    updated_at      = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile: {self.user.username}"


# ---------------------------------------------------------------------------
# PasswordResetToken
# ---------------------------------------------------------------------------

class PasswordResetToken(models.Model):
    """
    Secure one-time token for password reset.
    Issued by admin or system — not self-service registration.
    """
    user        = models.ForeignKey(CMUser, on_delete=models.CASCADE, related_name='reset_tokens')
    token       = models.CharField(max_length=255, unique=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    expires_at  = models.DateTimeField()
    is_used     = models.BooleanField(default=False)
    used_at     = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Reset token for {self.user.username}"

    @property
    def is_valid(self):
        return not self.is_used and timezone.now() < self.expires_at