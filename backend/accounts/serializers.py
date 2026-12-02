from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import User
from . import sheet_lookup


class UserSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()
    can_manage_users = serializers.SerializerMethodField()
    can_manage_all_classes = serializers.SerializerMethodField()
    can_view_reports = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "name",
            "role",
            "registration_number",
            "email_notifications",
            "date_joined",
            "is_active",
            "avatar_url",
            "perm_manage_users",
            "perm_manage_all_classes",
            "perm_view_reports",
            "can_manage_users",
            "can_manage_all_classes",
            "can_view_reports",
        )
        read_only_fields = (
            "id",
            "email",
            "role",
            "registration_number",
            "date_joined",
            "is_active",
            "avatar_url",
            "perm_manage_users",
            "perm_manage_all_classes",
            "perm_view_reports",
            "can_manage_users",
            "can_manage_all_classes",
            "can_view_reports",
        )

    def get_avatar_url(self, obj):
        if not obj.avatar:
            return None
        request = self.context.get("request")
        if request:
            return request.build_absolute_uri(obj.avatar.url)
        return obj.avatar.url

    def get_can_manage_users(self, obj):
        return obj.can_manage_users()

    def get_can_manage_all_classes(self, obj):
        return obj.can_manage_all_classes()

    def get_can_view_reports(self, obj):
        return obj.can_view_reports()


class AdminUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, min_length=8)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "name",
            "role",
            "is_active",
            "perm_manage_users",
            "perm_manage_all_classes",
            "perm_view_reports",
            "date_joined",
            "password",
        )
        read_only_fields = ("id", "date_joined")

    def validate_role(self, value):
        if value not in User.Role.values:
            raise serializers.ValidationError("Invalid role.")
        return value

    def _guard_last_admin(self, instance, attrs):
        if not instance or instance.role != User.Role.ADMIN:
            return
        new_role = attrs.get("role", instance.role)
        new_active = attrs.get("is_active", instance.is_active)
        if new_role == User.Role.ADMIN and new_active:
            return
        others = User.objects.filter(role=User.Role.ADMIN, is_active=True).exclude(pk=instance.pk)
        if not others.exists():
            raise serializers.ValidationError("Cannot demote or deactivate the last admin.")

    def validate(self, attrs):
        self._guard_last_admin(self.instance, attrs)
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        if not password:
            raise serializers.ValidationError({"password": "Password is required."})
        return User.objects.create_user(password=password, **validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for key, value in validated_data.items():
            setattr(instance, key, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class RegisterSerializer(serializers.Serializer):
    registration_number = serializers.CharField(max_length=50)
    password = serializers.CharField(write_only=True, min_length=8)

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate_registration_number(self, value):
        return sheet_lookup.normalize_reg(value)

    def validate(self, attrs):
        reg = attrs["registration_number"]
        if not reg:
            raise serializers.ValidationError(
                {"registration_number": "Enter a registration number."}
            )
        if User.objects.filter(registration_number__iexact=reg).exists():
            raise serializers.ValidationError(
                {
                    "registration_number": "An account already exists for this registration number."
                }
            )
        record, error = sheet_lookup.lookup_registration(reg)
        if error:
            raise serializers.ValidationError({"registration_number": error})
        if not record:
            raise serializers.ValidationError(
                {
                    "registration_number": "Registration number not found in the student or teacher list."
                }
            )
        if record["role"] not in (User.Role.STUDENT, User.Role.TEACHER):
            raise serializers.ValidationError(
                {"registration_number": "Role must be student or teacher."}
            )
        if User.objects.filter(email__iexact=record["email"]).exists():
            raise serializers.ValidationError(
                {"email": "An account already exists for this email."}
            )
        attrs["record"] = record
        return attrs

    def create(self, validated_data):
        record = validated_data["record"]
        return User.objects.create_user(
            email=record["email"],
            name=record["name"],
            role=record["role"],
            registration_number=record["registration_number"],
            password=validated_data["password"],
        )


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField()
    new_password = serializers.CharField(min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()


class ResetPasswordSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(min_length=8)

    def validate_new_password(self, value):
        validate_password(value)
        return value
