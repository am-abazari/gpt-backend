from django.urls import path

from .views import MessageAttachmentsListView

app_name = 'messages'

urlpatterns = [
    path('<int:message_id>/attachments/', MessageAttachmentsListView.as_view(), name='attachments'),
]
