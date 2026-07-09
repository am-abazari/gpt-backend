from django.db import models


class AIModel(models.Model):
    """Represents a (mock) AI model available in the system, e.g. GPT-3.5,
    GPT-4, Claude-3."""

    name = models.CharField(max_length=100, unique=True)
    provider = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    requires_premium = models.BooleanField(
        default=False,
        help_text='If true, only premium (paid) users may use this model.',
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.provider})'
