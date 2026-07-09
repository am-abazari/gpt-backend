from rest_framework import permissions


class IsSuperUserOrReadOnly(permissions.BasePermission):
    """Anyone authenticated can read (list/retrieve). Only superusers may
    create/update/delete AI models."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return bool(request.user and request.user.is_authenticated and request.user.is_superuser)
