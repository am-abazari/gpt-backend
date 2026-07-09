from drf_spectacular.utils import OpenApiExample, extend_schema, extend_schema_view
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import viewsets

from conversations.serializers import ConversationSerializer

from .models import Project
from .permissions import IsProjectOwner
from .serializers import ProjectSerializer


@extend_schema_view(
    list=extend_schema(tags=['Projects'], summary="List the current user's projects"),
    retrieve=extend_schema(tags=['Projects']),
    create=extend_schema(
        tags=['Projects'],
        examples=[
            OpenApiExample(
                'Create project',
                value={'title': 'یادگیری زبان انگلیسی', 'description': 'مکالمات مرتبط با یادگیری زبان'},
                request_only=True,
            ),
        ],
    ),
    update=extend_schema(tags=['Projects']),
    partial_update=extend_schema(tags=['Projects']),
    destroy=extend_schema(tags=['Projects'], summary='Delete project (cascades to its conversations)'),
)
class ProjectViewSet(viewsets.ModelViewSet):
    lookup_value_regex = '[0-9]+'
    serializer_class = ProjectSerializer
    permission_classes = [IsProjectOwner]

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @extend_schema(tags=['Projects'], summary='List conversations that belong to this project')
    @action(detail=True, methods=['get'], url_path='conversations')
    def conversations(self, request, pk=None):
        project = self.get_object()
        qs = project.conversations.exclude(
            status='deleted'
        ).order_by('-created_at')
        page = self.paginate_queryset(qs)
        serializer = ConversationSerializer(page or qs, many=True)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)
