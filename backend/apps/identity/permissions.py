from rest_framework.permissions import BasePermission


class IsManager(BasePermission):
    """Allow only active users with the exact operational MANAGER role."""

    message = "Manager access is required."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and getattr(user, "staff_role", None) == "MANAGER"
        )
