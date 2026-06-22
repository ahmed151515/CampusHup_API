from rest_framework.viewsets import ViewSet
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenBlacklistView,
)
from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
    TokenRefreshSerializer,
    TokenBlacklistSerializer,
)
from rest_framework_simplejwt.token_blacklist.models import (
    OutstandingToken,
    BlacklistedToken,
)
from drf_spectacular.utils import extend_schema
from django.contrib.auth import get_user_model
from accounts.service import send_rest_password_email
from uuid import uuid4
from django.core.cache import cache
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

User = get_user_model()


class AuthViewSet(ViewSet):
    @extend_schema(
        tags=["auth"],
        request=TokenObtainPairSerializer,
        responses={200: TokenObtainPairSerializer},
    )
    @action(detail=False, methods=["post"], url_path="login")
    def login(self, request):
        view = TokenObtainPairView.as_view()
        return view(request._request)

    @extend_schema(
        tags=["auth"],
        request=TokenRefreshSerializer,
        responses={200: TokenRefreshSerializer},
    )
    @action(detail=False, methods=["post"], url_path="refresh")
    def refresh(self, request):
        view = TokenRefreshView.as_view()
        return view(request._request)

    @extend_schema(
        tags=["auth"],
        request=TokenBlacklistSerializer,
        responses={200: None},
    )
    @action(detail=False, methods=["post"], url_path="logout")
    def logout(self, request):
        view = TokenBlacklistView.as_view()
        return view(request._request)

    @extend_schema(tags=["auth"])
    @action(
        detail=False,
        methods=["post"],
        url_path="password-reset",
    )
    def password_reset(self, request):
        college_id = request.data.get("college_id", "").strip()

        user = User.objects.filter(college_id=college_id).first()

        if not user:
            return self._password_reset_response()

        code = str(uuid4())
        cache.set(f"rest_pass_{code}", college_id, timeout=10 * 60)

        send_rest_password_email(user, code)

        return self._password_reset_response()

    @extend_schema(tags=["auth"])
    @action(
        detail=False,
        methods=["post"],
        url_path="password-reset/confirm",
        url_name="password-reset-confirm",
    )
    def password_reset_confirm(self, request):
        code = request.data.get("code", "").strip()

        college_id = cache.get(f"rest_pass_{code}")

        if not college_id:
            return Response(
                {"detail": "invalid or expired code"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.filter(college_id=college_id).first()

        if not user:
            return Response(
                {"detail": "invalid or expired code"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        password = request.data.get("password", "").strip()

        try:
            validate_password(password, user=user)
        except ValidationError as exc:
            return Response(
                {"detail": exc.messages}, status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(password)
        user.save()
        self._blacklist_all_refresh_tokens(user)

        cache.delete(f"rest_pass_{code}")

        return Response(
            {"detail": "password reset successfully"}, status=status.HTTP_200_OK
        )

    def _password_reset_response(self):
        return Response(
            {"detail": "If the account exists, a password reset email has been sent."},
            status=status.HTTP_200_OK,
        )

    def _blacklist_all_refresh_tokens(self, user):
        tokens = OutstandingToken.objects.filter(user=user)

        for token in tokens:
            BlacklistedToken.objects.get_or_create(
                token=token,
            )
