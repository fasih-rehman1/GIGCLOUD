"""
CM Documents – accounts app – Serializers
=====================================
Covers: CMUser, UserProfile, PasswordResetToken
Rules from SOW:
  - Users cannot self-register
  - Only authorized admins create users
  - Role hierarchy enforced
"""

from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from .models import CMUser, UserProfile, PasswordResetToken


# ---------------------------------------------------------------------------
# UserProfile Serializer
# ---------------------------------------------------------------------------

class UserProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model  = UserProfile
        fields = [
            'id', 'phone', 'job_title', 'department',
            'avatar', 'timezone', 'language',
            'receive_emails', 'notes', 'updated_at',
        ]
        read_only_fields = ['updated_at']


# ---------------------------------------------------------------------------
# CMUser – List / Nested (read-only compact)
# ---------------------------------------------------------------------------

class CMUserMinimalSerializer(serializers.ModelSerializer):
    """Used for nested representations (e.g. created_by, registered_by)."""
    full_name = serializers.ReadOnlyField()

    class Meta:
        model  = CMUser
        fields = ['id', 'username', 'email', 'full_name', 'cm_role']


# ---------------------------------------------------------------------------
# CMUser – Read (detailed)
# ---------------------------------------------------------------------------

class CMUserDetailSerializer(serializers.ModelSerializer):
    full_name      = serializers.ReadOnlyField()
    registered_by  = CMUserMinimalSerializer(read_only=True)
    profile        = UserProfileSerializer(read_only=True)

    class Meta:
        model  = CMUser
        fields = [
            'id', 'username', 'email',
            'first_name', 'last_name', 'full_name',
            'cm_role', 'is_active',
            'registered_by', 'profile',
            'date_joined', 'last_login_at', 'updated_at',
        ]
        read_only_fields = ['date_joined', 'last_login_at', 'updated_at']


# ---------------------------------------------------------------------------
# CMUser – Create (admin only)
# ---------------------------------------------------------------------------

class CMUserCreateSerializer(serializers.ModelSerializer):
    """
    Admin creates a user.
    Password is set by admin and must meet validation requirements.
    registered_by is injected from request.user in the view.
    """
    password         = serializers.CharField(write_only=True, validators=[validate_password])
    confirm_password = serializers.CharField(write_only=True)
    profile          = UserProfileSerializer(required=False)

    class Meta:
        model  = CMUser
        fields = [
            'username', 'email',
            'first_name', 'last_name',
            'cm_role', 'password', 'confirm_password',
            'profile',
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('confirm_password'):
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        return attrs

    def validate_cm_role(self, value):
        """
        Enforce role assignment rules from SOW:
          - Only CM_Management can assign CM_Management or CM_Coders roles
          - CM_Administrators can assign Client_Admin, Project_Admin, Group_Lead, Group_Member
        """
        request = self.context.get('request')
        if not request:
            return value

        creator_role = request.user.cm_role
        restricted_roles = ('CM_Management', 'CM_Coders', 'CM_Administrators')

        if value in restricted_roles and creator_role != 'CM_Management':
            raise serializers.ValidationError(
                f"Only CM_Management can assign the '{value}' role."
            )
        return value

    def create(self, validated_data):
        profile_data = validated_data.pop('profile', None)
        password     = validated_data.pop('password')
        user         = CMUser(**validated_data)
        user.set_password(password)
        user.save()

        if profile_data:
            UserProfile.objects.create(user=user, **profile_data)
        else:
            UserProfile.objects.create(user=user)

        return user


# ---------------------------------------------------------------------------
# CMUser – Update (partial allowed)
# ---------------------------------------------------------------------------

class CMUserUpdateSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(required=False)

    class Meta:
        model  = CMUser
        fields = [
            'first_name', 'last_name',
            'email', 'cm_role', 'is_active', 'profile',
        ]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop('profile', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if profile_data:
            profile, _ = UserProfile.objects.get_or_create(user=instance)
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()

        return instance


# ---------------------------------------------------------------------------
# Change Password (by admin or self)
# ---------------------------------------------------------------------------

class ChangePasswordSerializer(serializers.Serializer):
    old_password     = serializers.CharField(write_only=True)
    new_password     = serializers.CharField(write_only=True, validators=[validate_password])
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        return attrs

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value


# ---------------------------------------------------------------------------
# Login Serializer
# ---------------------------------------------------------------------------

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        from django.contrib.auth import authenticate
        user = authenticate(
            username=attrs['username'],
            password=attrs['password'],
        )
        if not user:
            raise serializers.ValidationError("Invalid credentials.")
        if not user.is_active:
            raise serializers.ValidationError("This account is inactive.")
        attrs['user'] = user
        return attrs


# ---------------------------------------------------------------------------
# Password Reset Token
# ---------------------------------------------------------------------------

class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not CMUser.objects.filter(email=value, is_active=True).exists():
            raise serializers.ValidationError("No active user with this email.")
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    token            = serializers.CharField()
    new_password     = serializers.CharField(write_only=True, validators=[validate_password])
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})

        try:
            token_obj = PasswordResetToken.objects.get(token=attrs['token'])
        except PasswordResetToken.DoesNotExist:
            raise serializers.ValidationError({"token": "Invalid token."})

        if not token_obj.is_valid:
            raise serializers.ValidationError({"token": "Token has expired or already been used."})

        attrs['token_obj'] = token_obj
        return attrs