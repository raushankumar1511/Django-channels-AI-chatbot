from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ThreadViewset

router = DefaultRouter()
router.register("threads", ThreadViewset, basename="threads")

urlpatterns = [
    path("", include(router.urls)),
]
