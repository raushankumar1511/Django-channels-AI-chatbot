import requests
from django.conf import settings
from django.shortcuts import redirect
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from common.constants import AUTH_URL, TOKEN_URL, USERINFO_URL
from common.token_handler import TokenHandler

from .models import User
from .serializer import LogoutSerializer, RefreshTokenSerializer, UserSerializer


class GoogleCallbackView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        code = request.GET.get("code")
        if not code:
            return Response(
                {"error": "Missing authorization code"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Exchange code for tokens
        data = {
            "code": code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        }
        response = requests.post(TOKEN_URL, data=data)
        tokens = response.json()
        if "error" in tokens:
            return Response(
                {"error": "Failed to obtain tokens", "details": tokens},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Get user info from Google
        userinfo_resp = requests.get(
            USERINFO_URL,
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
        )
        userinfo = userinfo_resp.json()

        email = userinfo.get("email")
        google_id = userinfo.get("id")
        if not email or not google_id:
            return Response(
                {"error": "Failed to fetch user info"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": email.split("@")[0] + str(google_id)[-4:],
                    "google_id": google_id,
                    "profile_picture": userinfo.get("picture"),
                    "first_name": userinfo.get("given_name", ""),
                    "last_name": userinfo.get("family_name", ""),
                },
            )
            if not created:
                user.profile_picture = userinfo.get("picture")
                user.save()

            tokens = TokenHandler.generate_tokens_for_user(user=user)
            user_dict = UserSerializer(user).data
            response_data = {**tokens, "user": user_dict}
            return Response(
                response_data,
                status=status.HTTP_200_OK,
            )

        except Exception as e:
            return Response(
                {"error": "Failed to process user", "details": str(e)}, status=500
            )


class GoogleLoginView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        google_auth_url = (
            f"{AUTH_URL}"
            "?response_type=code"
            f"&client_id={settings.GOOGLE_CLIENT_ID}"
            f"&redirect_uri={settings.GOOGLE_REDIRECT_URI}"
            "&scope=openid%20email%20profile"
            "&access_type=offline"
            "&prompt=consent"
        )
        return redirect(google_auth_url)


class LogoutView(APIView):
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(
            {"message": "Successfully logged out."},
            status=status.HTTP_200_OK,
        )


class RefreshTokenView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RefreshTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response(
            {"access_token": serializer.validated_data["access_token"]},
            status=status.HTTP_200_OK,
        )


class ProfieView(APIView):
    permission_classes = []

    def get(self, request):
        print(request.user)
        if not request.user:
            print("not user found")
        if request.user.is_anonymous:
            print("user is anonymous")
        return Response({"hellos": "hey"})
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
