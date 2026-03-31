from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Thread
from .serializers import ThreadMessageSerializer, ThreadSerializer


class ThreadViewset(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """
    ThreadViewset to create update and delete a thread.
    """

    queryset = Thread.objects.all()
    serializer_class = ThreadSerializer

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(methods=["get"], detail=True, url_path="messages")
    def get_thread_messages(self, request, pk=None):
        thread = self.get_object()
        messages = thread.messages.order_by("-created_at")

        page = self.paginate_queryset(messages)
        if page is not None:
            serializer = ThreadMessageSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = ThreadMessageSerializer(messages, many=True)
        return Response(serializer.data)
