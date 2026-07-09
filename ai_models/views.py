from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets

from .models import AIModel
from .permissions import IsSuperUserOrReadOnly
from .serializers import AIModelSerializer


@extend_schema_view(
    list=extend_schema(tags=['AI Models'], summary='List supported AI models'),
    retrieve=extend_schema(tags=['AI Models']),
    create=extend_schema(tags=['AI Models'], summary='(Superuser only) create a model'),
    update=extend_schema(tags=['AI Models']),
    partial_update=extend_schema(tags=['AI Models']),
    destroy=extend_schema(tags=['AI Models']),
)
class AIModelViewSet(viewsets.ModelViewSet):
    """Read-only for regular users. Superusers may perform full CRUD."""

    queryset = AIModel.objects.all()
    serializer_class = AIModelSerializer
    permission_classes = [IsSuperUserOrReadOnly]
