from django.contrib.auth.models import AbstractUser
from django.db import models

from common.base_model import BaseModel
from common.enums import GenderEnum


class User(AbstractUser, BaseModel):
    email = models.EmailField(unique=True)
    google_id = models.CharField(max_length=255, unique=True, blank=True, null=True)
    profile_picture = models.CharField(max_length=255, null=True, blank=True)
    gender = models.CharField(
        max_length=10,
        choices=GenderEnum.choices(),
        default=GenderEnum.OTHER.value,
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return self.username

    class Meta:
        db_table = "users"
