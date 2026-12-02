from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Пользователь портала: логин/пароль/email из AbstractUser + ФИО."""
    full_name = models.CharField('ФИО', max_length=150)

    def __str__(self):
        return self.username
