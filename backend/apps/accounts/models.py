from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.Model):
    """Глобальная роль: admin, steward, analyst, integrator."""

    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["code"]
        verbose_name = "роль"
        verbose_name_plural = "роли"

    def __str__(self) -> str:
        return self.name


class User(AbstractUser):
    roles = models.ManyToManyField(Role, blank=True, related_name="users")

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"

    @property
    def full_name(self) -> str:
        name = f"{self.first_name} {self.last_name}".strip()
        return name or self.username

    @property
    def role_codes(self) -> list[str]:
        return list(self.roles.values_list("code", flat=True))

    def __str__(self) -> str:
        return self.full_name
