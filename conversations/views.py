from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiExample, OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import generics, parsers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Attachment, Conversation, Message
from .permissions import IsConversationOwner, IsMessageOwner
from .serializers import (
    AttachmentSerializer,
    ConversationSerializer,
    MessageCreateSerializer,
    MessageSerializer,
)
from .services import build_conversation_title_from_message, generate_mock_ai_response
from .throttles import DailyMessageThrottle


@extend_schema_view(
    list=extend_schema(tags=['Conversations'], summary="List the current user's conversations"),
    retrieve=extend_schema(tags=['Conversations']),
    create=extend_schema(
        tags=['Conversations'],
        examples=[
            OpenApiExample(
                'Create conversation',
                value={'title': 'گفتگوی جدید', 'ai_model': 1, 'assistant': None, 'project': None},
                request_only=True,
            ),
        ],
    ),
    partial_update=extend_schema(
        tags=['Conversations'],
        examples=[OpenApiExample('Rename conversation', value={'title': 'عنوان جدید'}, request_only=True)],
    ),
    destroy=extend_schema(tags=['Conversations'], summary='Soft-delete a conversation'),
)
class ConversationViewSet(viewsets.ModelViewSet):
    lookup_value_regex = '[0-9]+'
    serializer_class = ConversationSerializer
    permission_classes = [IsConversationOwner]
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']
    parser_classes = [parsers.JSONParser, parsers.MultiPartParser, parsers.FormParser]

    def get_queryset(self):
        qs = Conversation.objects.filter(owner=self.request.user)
        if self.action == 'list':
            qs = qs.exclude(status=Conversation.Status.DELETED)
        return qs

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_destroy(self, instance):
        # Soft delete: keep history in the DB instead of a hard delete.
        instance.soft_delete()

    @extend_schema(
        tags=['Conversations'],
        methods=['GET'],
        summary='Paginated message history for a conversation',
    )
    @extend_schema(
        tags=['Conversations'],
        methods=['POST'],
        summary='Send a new message (optionally with a file attachment) and get the AI (mock) reply',
        request={
            'multipart/form-data': MessageCreateSerializer,
            'application/json': MessageCreateSerializer,
        },
        examples=[
            OpenApiExample('Send message (JSON)', value={'content': 'سلام، حالت چطوره؟'}, request_only=True),
        ],
    )
    @action(
        detail=True, methods=['get', 'post'], url_path='messages',
        throttle_classes=[DailyMessageThrottle],
    )
    def messages(self, request, pk=None):
        conversation = self.get_object()  # enforces IsConversationOwner (cross-reference validation)

        if request.method == 'GET':
            qs = conversation.messages.all().order_by('created_at')
            page = self.paginate_queryset(qs)
            serializer = MessageSerializer(page or qs, many=True)
            if page is not None:
                return self.get_paginated_response(serializer.data)
            return Response(serializer.data)

        # POST: create the user's message (+ optional file), then a mock AI reply.
        serializer = MessageCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_message = Message.objects.create(
            conversation=conversation,
            role=Message.Role.USER,
            content=serializer.validated_data['content'],
        )

        uploaded_file = serializer.validated_data.get('file')
        if uploaded_file:
            Attachment.objects.create(message=user_message, file=uploaded_file)

        if not conversation.title:
            conversation.title = build_conversation_title_from_message(user_message.content)
            conversation.save(update_fields=['title'])

        ai_reply = Message.objects.create(
            conversation=conversation,
            role=Message.Role.ASSISTANT,
            content=generate_mock_ai_response(conversation, user_message),
        )

        return Response(
            {
                'user_message': MessageSerializer(user_message).data,
                'assistant_message': MessageSerializer(ai_reply).data,
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema(tags=['Messages'], summary='List/download attachments for a given message')
class MessageAttachmentsListView(generics.ListAPIView):
    serializer_class = AttachmentSerializer
    permission_classes = [IsMessageOwner]

    def get_message(self):
        message = get_object_or_404(Message, pk=self.kwargs['message_id'])
        self.check_object_permissions(self.request, message)
        return message

    def get_queryset(self):
        message = self.get_message()
        return message.attachments.all()
