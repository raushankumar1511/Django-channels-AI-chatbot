from rest_framework import serializers
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from common.token_handler import TokenHandler

from .models import User


class LogoutSerializer(serializers.Serializer):
    refresh_token = serializers.CharField()

    def validate_refresh_token(self, value):
        TokenHandler.blacklist_refresh_token(value)
        return value


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
            "profile_picture",
            "gender",
            "created_at",
            "updated_at",
            "is_staff",
        )


class RefreshTokenSerializer(serializers.Serializer):
    refresh_token = serializers.CharField()

    def validate(self, attrs: dict):
        try:
            refresh = RefreshToken(token=attrs.get("refresh_token"))
            attrs["access_token"] = str(refresh.access_token)
        except TokenError:
            raise serializers.ValidationError(
                {"refresh_token": ["Given token is expired or invalid."]}
            )
        return attrs
