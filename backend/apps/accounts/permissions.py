from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    """Allows access only to users with the admin role or Django superuser status."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.role == "admin" or request.user.is_superuser)
        )


class IsOwnerOrAdmin(BasePermission):
    """Object-level permission allowing owners (via .user or .farm.user) or admins."""

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role == "admin" or request.user.is_superuser:
            return True
        if hasattr(obj, "user"):
            return obj.user_id == request.user.id
        if hasattr(obj, "farm") and hasattr(obj.farm, "user_id"):
            return obj.farm.user_id == request.user.id
        return obj == request.user
