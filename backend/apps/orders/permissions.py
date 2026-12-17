from rest_framework.permissions import BasePermission


class StaffRolePermission(BasePermission):
    allowed_roles = ()

    def has_permission(self, request, view):
        user = request.user

        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and user.staff_role in self.allowed_roles
        )


class IsKitchenStaff(StaffRolePermission):
    allowed_roles = ("KITCHEN", "MANAGER")


class IsServiceStaff(StaffRolePermission):
    allowed_roles = ("SERVICE", "MANAGER")