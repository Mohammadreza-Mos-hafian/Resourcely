from django.utils import timezone
from django.db.models import Q
from django.db import transaction

from datetime import timedelta

from resources.models import Resource
from organizations.models import Membership
from accounts.models import User

from .models import Reservation
from .exceptions import (
    InvalidReservationTimeError,
    ReservationConflictError,
    ReservationDurationError,
    ResourceNotFoundError,
    ResourceUnavailableError,
    MembershipNotFoundError,
    ReservationNotCancellableError,
    ReservationNotApprovableError,
    ReservationNotRejectableError,
    ReservationReviewPermissionDeniedError,
)


@transaction.atomic
def create_reservation(
        *,
        user,
        resource_id,
        start_time,
        end_time,
        description=''
) -> Reservation:
    now = timezone.now()

    try:
        resource = Resource.objects.select_related(
            'organization',
        ).get(
            pk=resource_id,
        )
    except Resource.DoesNotExist as exc:
        raise ResourceNotFoundError(
            'Resource does not exist.'
        ) from exc

    if not resource.is_active or not resource.organization.is_active:
        raise ResourceUnavailableError(
            'Resource is not available.'
        )

    try:
        user_membership = Membership.objects.select_related(
            'organization',
        ).get(
            user=user,
            is_active=True,
            organization=resource.organization
        )
    except Membership.DoesNotExist as exc:
        raise MembershipNotFoundError(
            'Membership does not exist.'
        ) from exc

    if start_time >= end_time:
        raise InvalidReservationTimeError(
            'Start time must be before end time.'
        )

    if start_time <= now:
        raise InvalidReservationTimeError(
            'Reservation cannot be in the past.'
        )

    duration_minutes = (end_time - start_time).total_seconds() / 60

    is_below_min_duration = (
            duration_minutes < resource.min_reservation_duration_minutes
    )

    is_above_max_duration = (
            duration_minutes > resource.max_reservation_duration_minutes
    )

    if is_below_min_duration or is_above_max_duration:
        raise ReservationDurationError(
            'Reservation duration is outside the allowed range.'
        )

    has_conflict = resource.reservations.filter(
        Q(
            status=Reservation.ReservationStatus.CONFIRMED
        ) |
        Q(
            status=Reservation.ReservationStatus.PENDING,
            expires_at__gt=now
        ),
        start_time__lt=end_time,
        end_time__gt=start_time
    ).exists()

    if has_conflict:
        raise ReservationConflictError(
            'This resource is already reserved during this period.'
        )

    if resource.approval_policy == Resource.ResourceApprovalPolicy.AUTO:
        status = Reservation.ReservationStatus.CONFIRMED
        expires_at = None

    else:
        status = Reservation.ReservationStatus.PENDING
        expires_at = now + timedelta(minutes=30)

    reservation = Reservation.objects.create(
        resource=resource,
        requester=user_membership,
        start_time=start_time,
        end_time=end_time,
        status=status,
        description=description,
        expires_at=expires_at,
    )

    return reservation


def approve_reservation(
        *,
        reservation: Reservation,
        user: User
) -> Reservation:
    if reservation.status != Reservation.ReservationStatus.PENDING:
        raise ReservationNotApprovableError(
            'This reservation cannot be approved.'
        )

    reviewer = Membership.objects.filter(
        user=user,
        organization=reservation.resource.organization,
        is_active=True,
        role__in=[
            Membership.UserRole.ADMIN,
            Membership.UserRole.MANAGER,
        ]
    ).first()

    if not reviewer:
        raise ReservationReviewPermissionDeniedError(
            'You do not have permission to review this reservation.'
        )

    reservation.reviewer = reviewer
    reservation.reviewed_at = timezone.now()

    reservation.expires_at = None

    reservation.status = Reservation.ReservationStatus.CONFIRMED

    reservation.save(update_fields=[
        'status',
        'reviewer',
        'reviewed_at',
        'expires_at',
        'updated_at',
    ])

    return reservation


def reject_reservation(
        *,
        reservation: Reservation,
        user: User
) -> Reservation:
    if reservation.status != Reservation.ReservationStatus.PENDING:
        raise ReservationNotRejectableError(
            'This reservation cannot be rejected.'
        )

    reviewer = Membership.objects.filter(
        user=user,
        organization=reservation.resource.organization,
        is_active=True,
        role__in=[
            Membership.UserRole.ADMIN,
            Membership.UserRole.MANAGER,
        ]
    ).first()

    if not reviewer:
        raise ReservationReviewPermissionDeniedError(
            'You do not have permission to review this reservation.'
        )

    reservation.reviewer = reviewer
    reservation.reviewed_at = timezone.now()

    reservation.expires_at = None

    reservation.status = Reservation.ReservationStatus.REJECTED

    reservation.save(update_fields=[
        'status',
        'reviewer',
        'reviewed_at',
        'expires_at',
        'updated_at',
    ])

    return reservation


def cancel_reservation(
        *,
        reservation: Reservation
) -> Reservation:
    cancellable_statuses = [
        Reservation.ReservationStatus.PENDING,
        Reservation.ReservationStatus.CONFIRMED,
    ]

    if reservation.status not in cancellable_statuses:
        raise ReservationNotCancellableError(
            'This reservation cannot be cancelled.'
        )

    reservation.status = Reservation.ReservationStatus.CANCELLED

    reservation.save(update_fields=[
        'status',
        'updated_at'
    ])

    return reservation
