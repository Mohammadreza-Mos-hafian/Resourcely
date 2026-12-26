from django.urls import path

from .views import ReservationDetailAPIView, ReservationListAPIView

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
    )
]
