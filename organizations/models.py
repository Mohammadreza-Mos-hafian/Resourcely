from django.db import models
from django.db.models import Q
from django.utils.text import slugify
from django.conf import settings
from django.utils import timezone

from .validators import validate_time_zone


class Organization(models.Model):
    name = models.CharField(
        max_length=150,
    )

    slug = models.SlugField(
        max_length=255,
        unique=True,
        allow_unicode=True,
    )

    timezone = models.CharField(
        max_length=64,
        default='UTC',
        validators=[
            validate_time_zone,
        ]
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name, allow_unicode=True)
            slug = base_slug
            counter = 2

            while Organization.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class Membership(models.Model):
    class UserRole(models.TextChoices):
        ADMIN = 'admin'
        MANAGER = 'manager'
        EMPLOYEE = 'employee'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.RESTRICT,
        related_name='memberships',
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.RESTRICT,
        related_name='memberships',
    )

    role = models.CharField(
        max_length=16,
        choices=UserRole.choices,
    )

    is_active = models.BooleanField(
        default=True,
    )

    joined_at = models.DateTimeField(
        default=timezone.now,
    )

    deactivated_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'organization'],
                name='membership_user_organization_unique'
            ),

            models.CheckConstraint(
                condition=(
                        Q(is_active=True, deactivated_at__isnull=True) |
                        Q(is_active=False, deactivated_at__isnull=False)
                ),
                name='membership_activation_state_consistent',
            )
        ]
