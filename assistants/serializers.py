from rest_framework import serializers

from .models import Assistant


class AssistantSerializer(serializers.ModelSerializer):
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Assistant
        fields = (
            'id', 'title', 'description', 'system_prompt',
            'is_public', 'created_by', 'created_at',
        )
        read_only_fields = ('id', 'created_by', 'created_at')

    def validate_is_public(self, value):
        request = self.context['request']
        if value and not request.user.is_superuser:
            raise serializers.ValidationError(
                'Only superusers may create public/system-wide assistants.'
            )
        return value
