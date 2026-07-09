from django.db.models import Q
from drf_spectacular.utils import OpenApiExample, extend_schema, extend_schema_view
from rest_framework import viewsets

from .models import Assistant
from .permissions import IsOwnerOrPublicReadOnly
from .serializers import AssistantSerializer


@extend_schema_view(
    list=extend_schema(tags=['Assistants'], summary='List public + own assistants'),
    retrieve=extend_schema(tags=['Assistants']),
    create=extend_schema(
        tags=['Assistants'],
        examples=[
            OpenApiExample(
                'Create a translator assistant',
                value={
                    'title': 'مترجم انگلیسی به فارسی',
                    'description': 'دستیار ترجمه متن انگلیسی به فارسی روان',
                    'system_prompt': 'You are a professional English-to-Persian translator.',
                    'is_public': False,
                },
                request_only=True,
            ),
        ],
    ),
    update=extend_schema(tags=['Assistants']),
    partial_update=extend_schema(tags=['Assistants']),
    destroy=extend_schema(tags=['Assistants']),
)
class AssistantViewSet(viewsets.ModelViewSet):
    lookup_value_regex = '[0-9]+'
    """CRUD for assistants. Users see public assistants plus their own
    private ones, and may only modify assistants they created."""

    serializer_class = AssistantSerializer
    permission_classes = [IsOwnerOrPublicReadOnly]

    def get_queryset(self):
        user = self.request.user
        return Assistant.objects.filter(
            Q(is_public=True) | Q(created_by=user)
        ).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
