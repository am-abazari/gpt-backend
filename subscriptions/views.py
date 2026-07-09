from django.utils import timezone
from drf_spectacular.utils import OpenApiExample, extend_schema
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from conversations.models import Message
from users.models import User

from .models import SubscriptionPlan
from .serializers import (
    PurchaseSerializer,
    SubscriptionPlanSerializer,
    SubscriptionStatusSerializer,
)

FREE_DAILY_QUOTA = 50


@extend_schema(
    tags=['Subscriptions'],
    summary='Current subscription status and remaining daily quota',
    responses=SubscriptionStatusSerializer,
)
class SubscriptionStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        today = timezone.now().date()
        sent_today = Message.objects.filter(
            conversation__owner=user, role=Message.Role.USER, created_at__date=today
        ).count()

        if user.is_premium:
            quota = None
            remaining = None
        else:
            quota = FREE_DAILY_QUOTA
            remaining = max(quota - sent_today, 0)

        data = {
            'subscription_type': user.subscription_type,
            'daily_message_quota': quota,
            'messages_sent_today': sent_today,
            'remaining_messages_today': remaining,
        }
        return Response(SubscriptionStatusSerializer(data).data)


@extend_schema(tags=['Subscriptions'], summary='List available subscription plans')
class SubscriptionPlanListView(generics.ListAPIView):
    queryset = SubscriptionPlan.objects.filter(is_active=True)
    serializer_class = SubscriptionPlanSerializer
    permission_classes = [IsAuthenticated]


@extend_schema(
    tags=['Subscriptions'],
    request=PurchaseSerializer,
    responses={200: SubscriptionStatusSerializer},
    examples=[OpenApiExample('Purchase premium plan', value={'plan_id': 2}, request_only=True)],
)
class SubscriptionPurchaseView(APIView):
    """Upgrade/downgrade the current user's account to the given plan."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PurchaseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        plan = serializer.plan

        user = request.user
        user.subscription_type = plan.plan_type
        user.save(update_fields=['subscription_type'])

        return Response(
            {
                'detail': f'Subscription updated to {plan.name}.',
                'subscription_type': user.subscription_type,
            },
            status=status.HTTP_200_OK,
        )
