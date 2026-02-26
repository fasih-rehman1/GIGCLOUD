"""
CM Documents – accounts app – Views
===============================
All endpoints enforce SOW rules:
  - No self-registration
  - Role-based access via IsAdminOrCMManagement, CanRegisterUsers permissions
  - JWT-based authentication (djangorestframework-simplejwt)
"""

from django.utils import timezone
from django.contrib.auth import login, logout
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import CMUser, UserProfile, PasswordResetToken
from .serializers import (
    CMUserDetailSerializer,
    CMUserCreateSerializer,
    CMUserUpdateSerializer,
    CMUserMinimalSerializer,
    UserProfileSerializer,
    LoginSerializer,
    ChangePasswordSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
)
from .permissions import CanRegisterUsers, IsCMManagement, IsSelfOrAdmin


# ===========================================================================
# AUTH VIEWS
# ===========================================================================

class LoginView(APIView):
    """
    POST /api/accounts/login/
    Returns JWT access + refresh tokens.
    Updates last_login_at on success.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']
        user.last_login_at = timezone.now()
        user.save(update_fields=['last_login_at'])

        refresh = RefreshToken.for_user(user)
        return Response({
            'access':  str(refresh.access_token),
            'refresh': str(refresh),
            'user':    CMUserDetailSerializer(user).data,
        }, status=status.HTTP_200_OK)


class LogoutView(APIView):
    """
    POST /api/accounts/logout/
    Blacklists the refresh token.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'detail': 'Logged out successfully.'}, status=status.HTTP_200_OK)
        except Exception:
            return Response({'detail': 'Invalid token.'}, status=status.HTTP_400_BAD_REQUEST)


class RefreshTokenView(APIView):
    """
    POST /api/accounts/token/refresh/
    Returns new access token using refresh token.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        from rest_framework_simplejwt.serializers import TokenRefreshSerializer
        serializer = TokenRefreshSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


# ===========================================================================
# USER VIEWS
# ===========================================================================

class UserListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/accounts/users/       → List all users (admin only)
    POST /api/accounts/users/       → Create user (admin only — no self-registration)

    Filters: cm_role, is_active
    Search:  username, email, first_name, last_name
    """
    permission_classes = [permissions.IsAuthenticated, CanRegisterUsers]

    def get_queryset(self):
        qs = CMUser.objects.select_related('profile', 'registered_by').all()

        # Filters
        role   = self.request.query_params.get('role')
        active = self.request.query_params.get('is_active')
        search = self.request.query_params.get('search')

        if role:
            qs = qs.filter(cm_role=role)
        if active is not None:
            qs = qs.filter(is_active=active.lower() == 'true')
        if search:
            qs = qs.filter(
                username__icontains=search
            ) | qs.filter(
                email__icontains=search
            ) | qs.filter(
                first_name__icontains=search
            ) | qs.filter(
                last_name__icontains=search
            )
        return qs.distinct()

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CMUserCreateSerializer
        return CMUserDetailSerializer

    def perform_create(self, serializer):
        """Inject registered_by from request.user — admin is always the creator."""
        serializer.save(registered_by=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.save(registered_by=request.user)
        return Response(
            CMUserDetailSerializer(user).data,
            status=status.HTTP_201_CREATED,
        )


class UserRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/accounts/users/<id>/   → Get user detail
    PATCH  /api/accounts/users/<id>/   → Update user (partial)
    DELETE /api/accounts/users/<id>/   → Deactivate user (soft delete)

    Self can view/edit own profile.
    Admins can view/edit all users.
    Only CM_Management can fully delete/deactivate.
    """
    permission_classes = [permissions.IsAuthenticated, IsSelfOrAdmin]
    queryset           = CMUser.objects.select_related('profile', 'registered_by').all()

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return CMUserUpdateSerializer
        return CMUserDetailSerializer

    def destroy(self, request, *args, **kwargs):
        """Soft delete — deactivate instead of delete."""
        user = self.get_object()
        user.is_active = False
        user.save(update_fields=['is_active'])
        return Response(
            {'detail': f"User '{user.username}' has been deactivated."},
            status=status.HTTP_200_OK,
        )


class MeView(generics.RetrieveUpdateAPIView):
    """
    GET   /api/accounts/me/   → Logged-in user's own profile
    PATCH /api/accounts/me/   → Update own profile
    """
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return CMUserUpdateSerializer
        return CMUserDetailSerializer


class ChangePasswordView(APIView):
    """
    POST /api/accounts/change-password/
    Authenticated user changes their own password.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request},
        )
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        return Response(
            {'detail': 'Password changed successfully.'},
            status=status.HTTP_200_OK,
        )


class AdminResetUserPasswordView(APIView):
    """
    POST /api/accounts/users/<id>/reset-password/
    Admin sets a new password for a specific user directly.
    Only CM_Management and CM_Administrators can do this.
    """
    permission_classes = [permissions.IsAuthenticated, IsCMManagement]

    def post(self, request, pk):
        try:
            user = CMUser.objects.get(pk=pk)
        except CMUser.DoesNotExist:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        new_password = request.data.get('new_password')
        if not new_password:
            return Response({'detail': 'new_password is required.'}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save()
        return Response(
            {'detail': f"Password reset for user '{user.username}'."},
            status=status.HTTP_200_OK,
        )


class ActivateDeactivateUserView(APIView):
    """
    POST /api/accounts/users/<id>/activate/
    POST /api/accounts/users/<id>/deactivate/
    Toggle user active status.
    """
    permission_classes = [permissions.IsAuthenticated, IsCMManagement]

    def post(self, request, pk, action):
        try:
            user = CMUser.objects.get(pk=pk)
        except CMUser.DoesNotExist:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        if action == 'activate':
            user.is_active = True
            msg = f"User '{user.username}' activated."
        elif action == 'deactivate':
            user.is_active = False
            msg = f"User '{user.username}' deactivated."
        else:
            return Response({'detail': 'Invalid action.'}, status=status.HTTP_400_BAD_REQUEST)

        user.save(update_fields=['is_active'])
        return Response({'detail': msg}, status=status.HTTP_200_OK)


# ===========================================================================
# PASSWORD RESET (Admin-issued token flow)
# ===========================================================================

class PasswordResetRequestView(APIView):
    """
    POST /api/accounts/password-reset/request/
    Admin triggers a reset token for a user.
    """
    permission_classes = [permissions.IsAuthenticated, IsCMManagement]

    def post(self, request):
        import uuid, datetime
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user  = CMUser.objects.get(email=serializer.validated_data['email'])
        token = PasswordResetToken.objects.create(
            user       = user,
            token      = str(uuid.uuid4()),
            expires_at = timezone.now() + datetime.timedelta(hours=24),
        )
        # In production: send token via email
        return Response(
            {'detail': 'Reset token created.', 'token': token.token},
            status=status.HTTP_201_CREATED,
        )


class PasswordResetConfirmView(APIView):
    """
    POST /api/accounts/password-reset/confirm/
    User sets new password using the reset token.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token_obj = serializer.validated_data['token_obj']
        user      = token_obj.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()

        token_obj.is_used = True
        token_obj.used_at = timezone.now()
        token_obj.save()

        return Response(
            {'detail': 'Password has been reset successfully.'},
            status=status.HTTP_200_OK,
        )


# ===========================================================================
# USER PROFILE
# ===========================================================================

class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    GET   /api/accounts/users/<id>/profile/
    PATCH /api/accounts/users/<id>/profile/
    """
    serializer_class   = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated, IsSelfOrAdmin]

    def get_object(self):
        user_id = self.kwargs.get('pk')
        profile, _ = UserProfile.objects.get_or_create(user_id=user_id)
        return profile