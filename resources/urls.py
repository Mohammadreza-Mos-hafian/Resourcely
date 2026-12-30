from django.urls import path

from reservations.views import ReservationAPIView

app_name = 'resources'

urlpatterns = [
    path(
        '<int:resource_id>/reserve/',
        ReservationAPIView.as_view(),
        name='resource-reserve'),
]
