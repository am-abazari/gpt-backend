from django.urls import path

from .views import (
    SubscriptionPlanListView,
    SubscriptionPurchaseView,
    SubscriptionStatusView,
)

app_name = 'subscriptions'

urlpatterns = [
    path('status/', SubscriptionStatusView.as_view(), name='status'),
    path('plans/', SubscriptionPlanListView.as_view(), name='plans'),
    path('purchase/', SubscriptionPurchaseView.as_view(), name='purchase'),
]
