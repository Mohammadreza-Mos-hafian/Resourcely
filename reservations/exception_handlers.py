from rest_framework.views import exception_handler
from rest_framework import status
from rest_framework.response import Response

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

exception_status_codes = {
    ReservationConflictError: status.HTTP_409_CONFLICT,
    InvalidReservationTimeError: status.HTTP_400_BAD_REQUEST,
    ReservationDurationError: status.HTTP_400_BAD_REQUEST,
    ResourceNotFoundError: status.HTTP_404_NOT_FOUND,
    ResourceUnavailableError: status.HTTP_409_CONFLICT,
    MembershipNotFoundError: status.HTTP_403_FORBIDDEN,
    ReservationNotCancellableError: status.HTTP_409_CONFLICT,
    ReservationNotApprovableError: status.HTTP_409_CONFLICT,
    ReservationNotRejectableError: status.HTTP_409_CONFLICT,
    ReservationReviewPermissionDeniedError: status.HTTP_403_FORBIDDEN,
}


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        return response

    for exception_class, status_code in exception_status_codes.items():
        if isinstance(exc, exception_class):
            return Response(
                {
                    'detail': str(exc),
                },
                status=status_code
            )

    return None
