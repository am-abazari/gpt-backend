from rest_framework import serializers

from .models import SubscriptionPlan


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = ('id', 'name', 'plan_type', 'price', 'daily_message_quota', 'description')


class SubscriptionStatusSerializer(serializers.Serializer):
    subscription_type = serializers.CharField()
    daily_message_quota = serializers.IntegerField(allow_null=True)
    messages_sent_today = serializers.IntegerField()
    remaining_messages_today = serializers.IntegerField(allow_null=True)


class PurchaseSerializer(serializers.Serializer):
    plan_id = serializers.IntegerField()

    def validate_plan_id(self, value):
        try:
            plan = SubscriptionPlan.objects.get(id=value, is_active=True)
        except SubscriptionPlan.DoesNotExist:
            raise serializers.ValidationError('Invalid or inactive plan id.')
        self.plan = plan
        return value
