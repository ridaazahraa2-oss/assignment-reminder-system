from datetime import timedelta

from django.conf import settings
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.mail import send_mail
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from . import sheet_lookup
from .serializers import (
    AdminUserSerializer,
    ChangePasswordSerializer,
    ForgotPasswordSerializer,
    RegisterSerializer,
    ResetPasswordSerializer,
    UserSerializer,
)

token_generator = PasswordResetTokenGenerator()


def tokens_for(user):
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": UserSerializer(user).data,
    }


class LookupView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        reg = request.query_params.get("registration_number") or ""
        if not sheet_lookup.normalize_reg(reg):
            return Response(
                {"error": "Enter a registration number."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        record, error = sheet_lookup.lookup_registration(reg)
        if error:
            return Response({"error": error}, status=status.HTTP_502_BAD_GATEWAY)
        if not record:
            return Response(
                {"error": "Registration number not found in the student or teacher list."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(record)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(tokens_for(user), status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = (request.data.get("email") or "").strip().lower()
        password = request.data.get("password") or ""
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return Response(
                {"error": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if user.is_locked():
            minutes = max(
                1,
                int((user.locked_until - timezone.now()).total_seconds() // 60),
            )
            return Response(
                {
                    "error": f"Account locked after too many failed attempts. Try again in {minutes} minutes.",
                    "code": "LOCKED",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        if not user.check_password(password) or not user.is_active:
            user.failed_login_count += 1
            if user.failed_login_count >= settings.LOGIN_FAILURE_LIMIT:
                user.locked_until = timezone.now() + timedelta(
                    minutes=settings.LOGIN_LOCKOUT_MINUTES
                )
                user.failed_login_count = 0
                user.save(update_fields=["failed_login_count", "locked_until"])
                return Response(
                    {
                        "error": "Account locked for 15 minutes after 5 failed login attempts.",
                        "code": "LOCKED",
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )
            user.save(update_fields=["failed_login_count"])
            remaining = settings.LOGIN_FAILURE_LIMIT - user.failed_login_count
            return Response(
                {
                    "error": f"Invalid email or password. {remaining} attempt(s) remaining."
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        user.failed_login_count = 0
        user.locked_until = None
        user.save(update_fields=["failed_login_count", "locked_until"])
        return Response(tokens_for(user))


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.check_password(serializer.validated_data["current_password"]):
            return Response(
                {"error": "Current password is incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password"])
        return Response({"detail": "Password updated."})


class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        if not settings.EMAIL_IS_CONFIGURED:
            return Response(
                {
                    "error": (
                        "Password reset email is not configured. Add your Resend API key to "
                        "EMAIL_HOST_PASSWORD and a verified From address to DEFAULT_FROM_EMAIL, "
                        "then restart the server."
                    )
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = User.objects.filter(email__iexact=email).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = token_generator.make_token(user)
            reset_url = f"{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}"
            try:
                send_mail(
                    subject="Reset your ARS password",
                    message=(
                        f"Hello {user.name},\n\n"
                        f"Reset your password using this link (valid for a limited time):\n"
                        f"{reset_url}\n\n"
                        "If you did not request this, ignore this email."
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
            except Exception:
                return Response(
                    {"error": "Could not send reset email. Check the Resend API key and From address."},
                    status=status.HTTP_502_BAD_GATEWAY,
                )
        return Response(
            {"detail": "If that email is registered, a reset link has been sent."}
        )


class ResetPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            uid = force_str(urlsafe_base64_decode(serializer.validated_data["uid"]))
            user = User.objects.get(pk=uid)
        except (ValueError, User.DoesNotExist, OverflowError, TypeError):
            return Response(
                {"error": "Invalid reset link."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not token_generator.check_token(user, serializer.validated_data["token"]):
            return Response(
                {"error": "Reset link is invalid or has expired."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.set_password(serializer.validated_data["new_password"])
        user.failed_login_count = 0
        user.locked_until = None
        user.save(update_fields=["password", "failed_login_count", "locked_until"])
        return Response({"detail": "Password has been reset. You can log in now."})


class UserDirectoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = User.objects.filter(is_active=True).exclude(pk=request.user.pk)
        q = request.query_params.get("q")
        if q:
            qs = qs.filter(models_q(q))
        return Response(UserSerializer(qs[:100], many=True).data)


class UserListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not request.user.can_manage_users():
            return Response({"error": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        qs = User.objects.all()
        q = request.query_params.get("q")
        role = request.query_params.get("role")
        if q:
            qs = qs.filter(models_q(q))
        if role:
            qs = qs.filter(role=role)
        return Response(AdminUserSerializer(qs, many=True).data)

    def post(self, request):
        if not request.user.can_manage_users():
            return Response({"error": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        serializer = AdminUserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(AdminUserSerializer(user).data, status=status.HTTP_201_CREATED)


class UserAdminDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        if not request.user.can_manage_users():
            return Response({"error": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        try:
            target = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({"error": "User not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = AdminUserSerializer(target, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(AdminUserSerializer(target).data)


def models_q(q):
    from django.db.models import Q

    return Q(name__icontains=q) | Q(email__icontains=q)
