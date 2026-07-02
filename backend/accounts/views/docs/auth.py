from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse, inline_serializer
from rest_framework import serializers
from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
    TokenRefreshSerializer,
    TokenBlacklistSerializer,
)

auth_view_schema = extend_schema_view(
    login=extend_schema(
        tags=["Auth"],
        summary="User Login",
        description="Authenticates a user with email/college_id and password. Returns access and refresh JWT tokens.",
        request=TokenObtainPairSerializer,
        responses={
            200: TokenObtainPairSerializer,
            400: OpenApiResponse(description="Invalid login credentials."),
        },
    ),
    refresh=extend_schema(
        tags=["Auth"],
        summary="Refresh Access Token",
        description="Takes a refresh JWT token and returns a new access JWT token.",
        request=TokenRefreshSerializer,
        responses={
            200: TokenRefreshSerializer,
            401: OpenApiResponse(description="Token is invalid or expired."),
        },
    ),
    logout=extend_schema(
        tags=["Auth"],
        summary="User Logout",
        description="Blacklists the provided refresh JWT token to prevent future token refresh operations.",
        request=TokenBlacklistSerializer,
        responses={
            200: OpenApiResponse(description="Token successfully blacklisted/logged out."),
            400: OpenApiResponse(description="Token is invalid or already blacklisted."),
        },
    ),
    password_reset=extend_schema(
        tags=["Auth"],
        summary="Request Password Reset Link",
        description="Initiates the password reset process by sending a reset email if the user account is found.",
        request=inline_serializer(
            name="PasswordResetRequest",
            fields={"college_id": serializers.CharField(help_text="User's unique college ID")}
        ),
        responses={
            200: inline_serializer(
                name="PasswordResetResponse",
                fields={"detail": serializers.CharField(help_text="Standard response detail")}
            ),
            400: OpenApiResponse(description="Validation error."),
        },
    ),
    password_reset_confirm=extend_schema(
        tags=["Auth"],
        summary="Confirm Password Reset",
        description="Validates the temporary reset code and updates the user password, blacklisting all previous refresh tokens.",
        request=inline_serializer(
            name="PasswordResetConfirmRequest",
            fields={
                "code": serializers.CharField(help_text="The password reset code received in the email"),
                "password": serializers.CharField(help_text="The new password to set"),
            }
        ),
        responses={
            200: inline_serializer(
                name="PasswordResetConfirmResponse",
                fields={"detail": serializers.CharField(help_text="Success message")}
            ),
            400: OpenApiResponse(description="Code is invalid/expired, or password fails validation requirements."),
        },
    ),
)
