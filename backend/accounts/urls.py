from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    ChangePasswordView,
    ForgotPasswordView,
    LoginView,
    LookupView,
    MeView,
    RegisterView,
    ResetPasswordView,
    UserAdminDetailView,
    UserDirectoryView,
    UserListCreateView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("lookup/", LookupView.as_view(), name="sheet-lookup"),
    path("login/", LoginView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("me/", MeView.as_view(), name="me"),
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("forgot-password/", ForgotPasswordView.as_view(), name="forgot-password"),
    path("reset-password/", ResetPasswordView.as_view(), name="reset-password"),
    path("directory/", UserDirectoryView.as_view(), name="user-directory"),
    path("users/", UserListCreateView.as_view(), name="admin-users"),
    path("users/<int:pk>/", UserAdminDetailView.as_view(), name="admin-user-detail"),
]
