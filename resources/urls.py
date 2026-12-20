from django.urls import path

from reservations.views import ReservationAPIView

app_name = 'resources'

urlpatterns = [
    path(
        '<int:resource_id>/reservations/',
        ReservationAPIView.as_view(),
        name='create-reservation'),
]
