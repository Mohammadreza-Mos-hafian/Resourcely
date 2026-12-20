from rest_framework import serializers

from .models import Reservation


class CreateReservationSerializer(serializers.Serializer):
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    description = serializers.CharField(
        required=False,
        allow_blank=True,
    )

    def validate(self, attrs):
        if attrs['start_time'] >= attrs['end_time']:
            raise serializers.ValidationError(
                {
                    'end_time': 'End time must be after start time.'
                }
            )

        return attrs


class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = [
            'id',
            'resource',
            'start_time',
            'end_time',
            'status',
            'description'
        ]
