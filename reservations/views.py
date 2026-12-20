from rest_framework import status
from rest_framework.response import Response
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAuthenticated

from .models import Reservation
from .services import create_reservation
from .serializers import (
    CreateReservationSerializer,
    ReservationSerializer,
)


class ReservationAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CreateReservationSerializer

    def get_queryset(self):
        return Reservation.objects.filter(
            requester__user=self.request.user
        )

    def post(self, request, *args, **kwargs):
        resource_id = kwargs['resource_id']
        user = request.user

        input_serializer = CreateReservationSerializer(data=request.data)

        input_serializer.is_valid(raise_exception=True)

        validated_data = input_serializer.validated_data

        reservation = create_reservation(
            user=user,
            resource_id=resource_id,
            start_time=validated_data['start_time'],
            end_time=validated_data['end_time'],
            description=validated_data.get('description', '')
        )

        output_serializer = ReservationSerializer(reservation)

        return Response(
            output_serializer.data,
            status=status.HTTP_201_CREATED
        )
