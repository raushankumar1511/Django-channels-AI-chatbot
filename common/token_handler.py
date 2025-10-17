from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.tokens import RefreshToken, TokenError


class TokenHandler:
    """
    Utility class to handle token-related operations.
    """

    @staticmethod
    def generate_tokens_for_user(user):
        """
        Generate access and refresh tokens for a user.
        """
        refresh = RefreshToken.for_user(user)

        return {
            "access_token": str(refresh.access_token),
            "refresh_token": str(refresh),
        }

    @staticmethod
    def blacklist_refresh_token(refresh_token):
        """
        Blacklist a given refresh token.
        """
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError:
            raise ValidationError("Invalid refresh token")
