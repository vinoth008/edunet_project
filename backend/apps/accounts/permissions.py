from rest_framework.permissions import BasePermission


class IsAdminOrServiceCentre(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in ("ADMIN", "SERVICE_CENTRE")
        )


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and request.user.role == "ADMIN"
        )
