from rest_framework import permissions


class IsProjectOwner(permissions.BasePermission):
    """Only the owner of a project may view/edit/delete it."""

    def has_object_permission(self, request, view, obj):
        return obj.owner_id == request.user.id
