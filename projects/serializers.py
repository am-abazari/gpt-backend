from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import Project


class ProjectSerializer(serializers.ModelSerializer):
    owner = serializers.PrimaryKeyRelatedField(read_only=True)
    conversations_count = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = (
            'id', 'title', 'description', 'owner',
            'created_at', 'updated_at', 'conversations_count',
        )
        read_only_fields = ('id', 'owner', 'created_at', 'updated_at')

    @extend_schema_field(int)
    def get_conversations_count(self, obj):
        return obj.conversations.count()
