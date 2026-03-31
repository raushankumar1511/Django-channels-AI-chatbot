from rest_framework import serializers

from .models import Message, Thread


class ThreadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Thread
        exclude = ("updated_at",)
        read_only_fields = ("id", "user", "created_at", "updated_at")

    def validate_title(self, title: str):
        title = title.strip()[:30]

        if len(title) < 1:
            raise serializers.ValidationError(
                "Title cannot be blank pass the valid title.s"
            )

        return title


class ThreadMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        exclude = ("updated_at",)
        read_only_fields = ("id", "created_at", "updated_at")
