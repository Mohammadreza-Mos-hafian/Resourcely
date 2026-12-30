from rest_framework.permissions import BasePermission

from organizations.models import Membership


class CanReviewReservation(BasePermission):

    def has_object_permission(self, request, view, obj):
        organization = obj.resource.organization

        return Membership.objects.filter(
            user=request.user,
            organization=organization,
            is_active=True,
            role__in=[
                Membership.UserRole.ADMIN,
                Membership.UserRole.MANAGER,
            ]
        ).exists()


class IsReservationRequester(BasePermission):

    def has_object_permission(self, request, view, obj):
        return obj.requester.user_id == request.user.id
