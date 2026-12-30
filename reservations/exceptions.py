class ReservationError(Exception):
    pass


class InvalidReservationTimeError(ReservationError):
    pass


class ReservationConflictError(ReservationError):
    pass


class ReservationDurationError(ReservationError):
    pass


class ResourceNotFoundError(ReservationError):
    pass


class ResourceUnavailableError(ReservationError):
    pass


class MembershipNotFoundError(ReservationError):
    pass


class ReservationNotCancellableError(ReservationError):
    pass


class ReservationNotApprovableError(ReservationError):
    pass


class ReservationNotRejectableError(ReservationError):
    pass


class ReservationReviewPermissionDeniedError(ReservationError):
    pass
