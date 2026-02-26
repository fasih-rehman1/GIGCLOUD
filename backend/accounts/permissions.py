"""
CM Hub – accounts app – Permissions
=====================================
Custom DRF permission classes enforcing SOW role rules.
"""

from rest_framework.permissions import BasePermission


class IsCMManagement(BasePermission):
    """Only CM_Management role."""
    message = "Only CM_Management users can perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.cm_role == 'CM_Management'
        )


class IsCMManagementOrCoder(BasePermission):
    """CM_Management or CM_Coders — can create Organizations."""
    message = "Only CM_Management or CM_Coders can perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.cm_role in ('CM_Management', 'CM_Coders')
        )


class IsCMAdmin(BasePermission):
    """CM_Administrators and above."""
    message = "Only CM_Administrators or above can perform this action."

    ALLOWED_ROLES = ('CM_Management', 'CM_Coders', 'CM_Administrators')

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.cm_role in self.ALLOWED_ROLES
        )


class CanRegisterUsers(BasePermission):
    """
    SOW: Users may be registered by:
      CM_Administrators, Client_Admins, Project_Admins
      (and above: CM_Management, CM_Coders)
    """
    message = "You do not have permission to register users."

    ALLOWED_ROLES = (
        'CM_Management', 'CM_Coders', 'CM_Administrators',
        'Client_Admin', 'Project_Admin',
    )

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.cm_role in self.ALLOWED_ROLES
        )


class IsSelfOrAdmin(BasePermission):
    """
    Object-level: user can access their own record.
    CM_Management / CM_Administrators can access any user record.
    """
    ADMIN_ROLES = ('CM_Management', 'CM_Coders', 'CM_Administrators')

    def has_object_permission(self, request, view, obj):
        if request.user.cm_role in self.ADMIN_ROLES:
            return True
        return obj == request.user or getattr(obj, 'user', None) == request.user


class IsProjectAdminOrAbove(BasePermission):
    """Project_Admin and above."""
    ALLOWED_ROLES = (
        'CM_Management', 'CM_Coders',
        'CM_Administrators', 'Client_Admin', 'Project_Admin',
    )

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.cm_role in self.ALLOWED_ROLES
        )