"""
CM Documents – accounts app – URLs
"""

from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [

    # ── Auth ──────────────────────────────────────────────────────────────
    path('login/',                          views.LoginView.as_view(),                name='login'),
    path('logout/',                         views.LogoutView.as_view(),               name='logout'),
    path('token/refresh/',                  views.RefreshTokenView.as_view(),         name='token-refresh'),

    # ── Users ─────────────────────────────────────────────────────────────
    path('users/',                          views.UserListCreateView.as_view(),       name='user-list-create'),
    path('users/<int:pk>/',                 views.UserRetrieveUpdateDestroyView.as_view(), name='user-detail'),
    path('users/<int:pk>/profile/',         views.UserProfileView.as_view(),          name='user-profile'),
    path('users/<int:pk>/reset-password/',  views.AdminResetUserPasswordView.as_view(), name='admin-reset-password'),
    path('users/<int:pk>/<str:action>/',    views.ActivateDeactivateUserView.as_view(), name='user-activate-deactivate'),

    # ── Self ──────────────────────────────────────────────────────────────
    path('me/',                             views.MeView.as_view(),                   name='me'),
    path('change-password/',               views.ChangePasswordView.as_view(),        name='change-password'),

    # ── Password Reset ────────────────────────────────────────────────────
    path('password-reset/request/',         views.PasswordResetRequestView.as_view(), name='password-reset-request'),
    path('password-reset/confirm/',         views.PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
]