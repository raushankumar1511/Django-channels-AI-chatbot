from django.db import models

from common.base_model import BaseModel
from common.enums import RoleTypeEnum
from users.models import User


class Thread(BaseModel):
    title = models.CharField(max_length=200)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="threads")

    class Meta:
        db_table = "threads"

    def __str__(self):
        return f"Thread: {self.title}"


class Message(BaseModel):
    content = models.TextField()
    thread = models.ForeignKey(
        Thread, on_delete=models.CASCADE, related_name="messages"
    )
    role = models.CharField(max_length=20, choices=RoleTypeEnum.choices)

    class Meta:
        db_table = "messages"
