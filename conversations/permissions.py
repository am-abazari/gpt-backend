from rest_framework import permissions


class IsConversationOwner(permissions.BasePermission):
    """Only the owner of a conversation may view/edit/delete it (and its
    nested messages)."""

    def has_object_permission(self, request, view, obj):
        return obj.owner_id == request.user.id


class IsMessageOwner(permissions.BasePermission):
    """Only the owner of the parent conversation may access a message /
    its attachments."""

    def has_object_permission(self, request, view, obj):
        return obj.conversation.owner_id == request.user.id
