from rest_framework import permissions


class IsOwnerOrPublicReadOnly(permissions.BasePermission):
    """Public assistants are readable by anyone authenticated. Private
    assistants may only be viewed/edited/deleted by their creator."""

    def has_object_permission(self, request, view, obj):
        if obj.is_public:
            return request.method in permissions.SAFE_METHODS
        return obj.created_by_id == request.user.id
