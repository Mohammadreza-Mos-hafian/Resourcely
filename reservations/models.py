from django.db import models
from django.db.models import Q, F


class Reservation(models.Model):
    class ReservationStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'
        REJECTED = 'rejected', 'Rejected'
        EXPIRED = 'expired', 'Expired'

    resource = models.ForeignKey(
        'resources.Resource',
        on_delete=models.RESTRICT,
        related_name='reservations',
    )

    requester = models.ForeignKey(
        'organizations.Membership',
        on_delete=models.RESTRICT,
        related_name='requested_reservations',
    )

    reviewer = models.ForeignKey(
        'organizations.Membership',
        on_delete=models.RESTRICT,
        related_name='reviewed_reservations',
        null=True,
        blank=True,
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    start_time = models.DateTimeField()

    end_time = models.DateTimeField()

    status = models.CharField(
        max_length=16,
        choices=ReservationStatus.choices,
    )

    description = models.TextField(
        blank=True,
    )

    expires_at = models.DateTimeField(
        null=True,
        blank=True,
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
                condition=(
                        ~Q(status='pending') |
                        Q(expires_at__isnull=False)
                ),
                name='reservation_pending_requires_expires_at',
            ),
            models.CheckConstraint(
                condition=Q(
                    start_time__lt=F('end_time')
                ),
                name='reservation_start_before_end',
            ),
            models.CheckConstraint(
                condition=(
                        Q(reviewer__isnull=True, reviewed_at__isnull=True) |
                        Q(reviewer__isnull=False, reviewed_at__isnull=False)
                ),
                name='reservation_reviewer_reviewed_at_consistent',
            ),
            models.CheckConstraint(
                condition=Q(
                    status__in=[
                        'pending',
                        'confirmed',
                        'completed',
                        'cancelled',
                        'rejected',
                        'expired',
                    ]
                ),
                name='reservation_status_valid',
            ),
        ]
