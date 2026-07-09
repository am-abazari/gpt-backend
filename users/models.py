from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model extending Django's AbstractUser.

    Adds a `subscription_type` flag used across the app to gate access to
    premium AI models and to control the daily message quota.
    """

    class SubscriptionType(models.TextChoices):
        FREE = 'free', 'Free'
        PREMIUM = 'premium', 'Premium'

    email = models.EmailField(unique=True)
    subscription_type = models.CharField(
        max_length=10,
        choices=SubscriptionType.choices,
        default=SubscriptionType.FREE,
    )

    def __str__(self):
        return self.username

    @property
    def is_premium(self):
        return self.subscription_type == self.SubscriptionType.PREMIUM


class LinkedAccount(models.Model):
    """Represents a "quick account switch" link from one user (owner) to
    another user (linked_user). Created after the owner proves they know
    the credentials of the linked_user account. Once created, the owner can
    switch into the linked account without re-entering its password.
    """

    owner = models.ForeignKey(
        User, related_name='linked_accounts', on_delete=models.CASCADE
    )
    linked_user = models.ForeignKey(
        User, related_name='linked_by', on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('owner', 'linked_user')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.owner} -> {self.linked_user}'
