from django.db.models import Q
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from ai_models.models import AIModel
from assistants.models import Assistant
from projects.models import Project

from .models import Attachment, Conversation, Message


class AttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attachment
        fields = ('id', 'message', 'file', 'file_format', 'size', 'uploaded_at')
        read_only_fields = ('id', 'message', 'file_format', 'size', 'uploaded_at')


class MessageSerializer(serializers.ModelSerializer):
    attachments = AttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = Message
        fields = ('id', 'conversation', 'role', 'content', 'created_at', 'updated_at', 'attachments')
        read_only_fields = ('id', 'conversation', 'role', 'created_at', 'updated_at', 'attachments')


class MessageCreateSerializer(serializers.Serializer):
    """Used for POST /conversations/<id>/messages/. Accepts either JSON or
    multipart/form-data (when a `file` is attached)."""

    content = serializers.CharField()
    file = serializers.FileField(required=False, allow_null=True)

    def validate_content(self, value):
        if not value.strip():
            raise serializers.ValidationError('Message content cannot be empty.')
        return value


class ConversationSerializer(serializers.ModelSerializer):
    owner = serializers.PrimaryKeyRelatedField(read_only=True)
    ai_model_detail = serializers.SerializerMethodField()
    assistant_detail = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = (
            'id', 'title', 'status', 'owner', 'project', 'ai_model', 'assistant',
            'ai_model_detail', 'assistant_detail', 'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'owner', 'status', 'created_at', 'updated_at')

    @extend_schema_field({'type': 'object', 'nullable': True})
    def get_ai_model_detail(self, obj):
        return {'id': obj.ai_model_id, 'name': obj.ai_model.name} if obj.ai_model_id else None

    @extend_schema_field({'type': 'object', 'nullable': True})
    def get_assistant_detail(self, obj):
        return {'id': obj.assistant_id, 'title': obj.assistant.title} if obj.assistant_id else None

    def validate_project(self, project):
        if project is None:
            return project
        request = self.context['request']
        if project.owner_id != request.user.id:
            raise serializers.ValidationError('This project does not belong to you.')
        return project

    def validate_ai_model(self, ai_model):
        if not ai_model.is_active:
            raise serializers.ValidationError('This AI model is not active.')
        request = self.context['request']
        if ai_model.requires_premium and not request.user.is_premium:
            raise serializers.ValidationError(
                'This model is only available to premium users. Please upgrade your subscription.'
            )
        return ai_model

    def validate_assistant(self, assistant):
        if assistant is None:
            return assistant
        request = self.context['request']
        allowed = Assistant.objects.filter(
            Q(is_public=True) | Q(created_by=request.user)
        ).filter(pk=assistant.pk)
        if not allowed.exists():
            raise serializers.ValidationError('This assistant is not accessible to you.')
        return assistant
