from django.db import models


class SubscriptionPlan(models.Model):
    """A purchasable subscription plan (e.g. Free, Premium-Monthly)."""

    class PlanType(models.TextChoices):
        FREE = 'free', 'Free'
        PREMIUM = 'premium', 'Premium'

    name = models.CharField(max_length=100)
    plan_type = models.CharField(max_length=10, choices=PlanType.choices)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    daily_message_quota = models.PositiveIntegerField(
        null=True, blank=True,
        help_text='Null/blank means unlimited (typically for premium plans).',
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.name
