from django.urls import path

from .views import (
    ReservationDetailAPIView,
    ReservationListAPIView,
    CancelReservationAPIView,
    ApproveReservationAPIView,
    RejectReservationAPIView,
)

app_name = 'reservations'

urlpatterns = [
    path(
        '',
        ReservationListAPIView.as_view(),
        name='reservation-list'
    ),
    path(
        '<int:pk>/',
        ReservationDetailAPIView.as_view(),
        name='reservation-detail',
    ),
    path(
        '<int:pk>/cancel/',
        CancelReservationAPIView.as_view(),
        name='reservation-cancel',
    ),
    path(
        '<int:pk>/approve/',
        ApproveReservationAPIView.as_view(),
        name='reservation-approve',
    ),
    path(
        '<int:pk>/reject/',
        RejectReservationAPIView.as_view(),
        name='reservation-reject',
    ),
]
