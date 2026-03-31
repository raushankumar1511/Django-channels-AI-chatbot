from django.urls import path

from .views import (
    GoogleCallbackView,
    GoogleLoginView,
    LogoutView,
    ProfieView,
    RefreshTokenView,
)

urlpatterns = [
    path("login/", GoogleLoginView.as_view(), name="google_login"),
    path("auth/callback/", GoogleCallbackView.as_view(), name="google_callback"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("refresh/token/", RefreshTokenView.as_view(), name="refresh_token"),
    path("users/me/", ProfieView.as_view(), name="profile"),
]
