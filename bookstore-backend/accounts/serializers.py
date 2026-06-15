"""Serializers for user registration and profile access."""
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Expose non-sensitive fields of a user."""

    class Meta:
        model = User
        fields = ("id", "email", "full_name", "role", "date_joined")
        read_only_fields = ("id", "role", "date_joined")


class RegistrationSerializer(serializers.ModelSerializer):
    """Validate and create a new customer account (FR-1)."""

    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ("id", "email", "full_name", "password")

    def create(self, validated_data):
        return User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            full_name=validated_data.get("full_name", ""),
            role=User.Role.CUSTOMER,
        )
