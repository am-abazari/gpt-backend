from rest_framework import serializers

from .models import AIModel


class AIModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIModel
        fields = ('id', 'name', 'provider', 'is_active', 'requires_premium', 'description')
        read_only_fields = fields
