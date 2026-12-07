from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q


class Resource(models.Model):
    class ResourceCategory(models.TextChoices):
        MEETING_ROOM = 'meeting_room', 'Meeting Room'
        VEHICLE = 'vehicle', 'Vehicle'
        EQUIPMENT = 'equipment', 'Equipment'
        OTHER = 'other', 'Other'

    class ResourceApprovalPolicy(models.TextChoices):
        AUTO = 'auto', 'Automatic Approval'
        MANUAL = 'manual', 'Manual Approval'

    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.RESTRICT,
        related_name='resources',
    )

    name = models.CharField(
        max_length=128,
    )

    description = models.TextField(
        blank=True,
    )

    category = models.CharField(
        max_length=16,
        choices=ResourceCategory.choices,
    )

    approval_policy = models.CharField(
        max_length=8,
        choices=ResourceApprovalPolicy.choices,
    )

    min_reservation_duration_minutes = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1),
        ]
    )

    max_reservation_duration_minutes = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1),
        ]
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(min_reservation_duration_minutes__gte=1),
                name='resource_min_duration_min_1',
            ),
            models.CheckConstraint(
                condition=Q(max_reservation_duration_minutes__gte=1),
                name='resource_max_duration_min_1',
            ),
            models.CheckConstraint(
                condition=Q(
                    min_reservation_duration_minutes__lte=F(
                        'max_reservation_duration_minutes'
                    )
                ),
                name='resource_min_duration_lte_max_duration',
            ),
        ]
