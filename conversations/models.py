from django.conf import settings
from django.db import models


def attachment_upload_path(instance, filename):
    return f'attachments/user_{instance.message.conversation.owner_id}/{filename}'


class Conversation(models.Model):
    """Core chat entity. Belongs to exactly one user and (optionally) one
    project. Uses one AI model and (optionally) one assistant."""

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        ARCHIVED = 'archived', 'Archived'
        DELETED = 'deleted', 'Deleted'

    title = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='conversations', on_delete=models.CASCADE
    )
    project = models.ForeignKey(
        'projects.Project', related_name='conversations', on_delete=models.CASCADE,
        null=True, blank=True,
    )
    ai_model = models.ForeignKey(
        'ai_models.AIModel', related_name='conversations', on_delete=models.PROTECT
    )
    assistant = models.ForeignKey(
        'assistants.Assistant', related_name='conversations', on_delete=models.SET_NULL,
        null=True, blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return self.title or f'Conversation #{self.pk}'

    def soft_delete(self):
        self.status = self.Status.DELETED
        self.save(update_fields=['status'])


class Message(models.Model):
    """A single message inside a conversation."""

    class Role(models.TextChoices):
        USER = 'user', 'User'
        SYSTEM = 'system', 'System'
        ASSISTANT = 'assistant', 'Assistant'

    conversation = models.ForeignKey(
        Conversation, related_name='messages', on_delete=models.CASCADE
    )
    role = models.CharField(max_length=10, choices=Role.choices)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'[{self.role}] {self.content[:30]}'


class Attachment(models.Model):
    """A file uploaded together with a message."""

    message = models.ForeignKey(
        Message, related_name='attachments', on_delete=models.CASCADE
    )
    file = models.FileField(upload_to=attachment_upload_path)
    file_format = models.CharField(max_length=50, blank=True)
    size = models.PositiveIntegerField(default=0, help_text='Size in bytes.')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']

    def save(self, *args, **kwargs):
        if self.file and not self.size:
            self.size = self.file.size
        if self.file and not self.file_format:
            self.file_format = self.file.name.rsplit('.', 1)[-1] if '.' in self.file.name else ''
        super().save(*args, **kwargs)

    def __str__(self):
        return self.file.name
