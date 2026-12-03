from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from django.core.exceptions import ValidationError


def validate_time_zone(timezone):
    try:
        ZoneInfo(timezone)
    except ZoneInfoNotFoundError:
        raise ValidationError(
            message='Enter a valid IANA timezone identifier.',
        )
