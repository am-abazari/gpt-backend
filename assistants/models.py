from django.conf import settings
from django.db import models


class Assistant(models.Model):
    """A custom AI assistant with a title, description and a base system
    prompt that shapes the AI's behaviour (e.g. "You are a translator").

    Public assistants (created_by is null) are visible/usable by everyone.
    Private assistants are only usable/editable by their creator.
    """

    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    system_prompt = models.TextField()
    is_public = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='assistants',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text='Null for system-wide public assistants.',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
