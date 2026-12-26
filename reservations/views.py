from rest_framework import status
from rest_framework.response import Response
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.filters import SearchFilter, OrderingFilter

from django_filters.rest_framework import DjangoFilterBackend

from .models import Reservation
from .services import create_reservation
from .pagination import ReservationPagination
from .serializers import (
    CreateReservationSerializer,
    ReservationSerializer,
)


class ReservationAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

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


class ReservationDetailAPIView(GenericAPIView):
    serializer_class = ReservationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Reservation.objects.filter(
            requester__user=self.request.user
        )

    def get(self, request, *args, **kwargs):
        reservation = self.get_object()

        serializer = self.get_serializer(reservation)

        return Response(serializer.data)


class ReservationListAPIView(GenericAPIView):
    serializer_class = ReservationSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = ReservationPagination

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = [
        'status',
        'resource',
    ]

    search_fields = [
        'resource__name',
        'description',
    ]

    ordering_fields = [
        'created_at',
        'start_time',
        'end_time',
    ]

    ordering = [
        '-created_at',
        '-id',
    ]

    def get_queryset(self):
        return Reservation.objects.filter(
            requester__user=self.request.user
        )

    def get(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)

        serializer = self.get_serializer(
            page,
            many=True
        )

        return self.get_paginated_response(serializer.data)
