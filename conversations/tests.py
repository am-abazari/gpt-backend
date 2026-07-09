from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from ai_models.models import AIModel
from assistants.models import Assistant

from .models import Conversation, Message

User = get_user_model()


class ConversationTests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='c1', email='c1@example.com', password='Pass12345')
        self.user2 = User.objects.create_user(username='c2', email='c2@example.com', password='Pass12345')
        self.free_model = AIModel.objects.create(name='GPT-3.5', provider='OpenAI', requires_premium=False)
        self.premium_model = AIModel.objects.create(name='GPT-4', provider='OpenAI', requires_premium=True)
        self.assistant = Assistant.objects.create(
            title='Translator', system_prompt='Translate everything.', is_public=True
        )

    def test_create_conversation(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.post(
            '/api/conversations/', {'title': 'Hello', 'ai_model': self.free_model.id}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['owner'], self.user1.id)

    def test_free_user_cannot_use_premium_model(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.post(
            '/api/conversations/', {'title': 'Hi', 'ai_model': self.premium_model.id}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_send_message_returns_mock_ai_reply(self):
        self.client.force_authenticate(user=self.user1)
        conv = Conversation.objects.create(owner=self.user1, ai_model=self.free_model)
        response = self.client.post(
            f'/api/conversations/{conv.id}/messages/', {'content': 'Hello there'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('GPT-3.5', response.data['assistant_message']['content'])
        self.assertEqual(conv.messages.count(), 2)

    def test_cannot_send_message_to_other_users_conversation(self):
        conv = Conversation.objects.create(owner=self.user1, ai_model=self.free_model)
        self.client.force_authenticate(user=self.user2)
        response = self.client.post(
            f'/api/conversations/{conv.id}/messages/', {'content': 'Hacking attempt'}, format='json'
        )
        self.assertIn(response.status_code, (status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND))

    def test_list_messages_paginated(self):
        self.client.force_authenticate(user=self.user1)
        conv = Conversation.objects.create(owner=self.user1, ai_model=self.free_model)
        for i in range(3):
            Message.objects.create(conversation=conv, role='user', content=f'msg {i}')
        response = self.client.get(f'/api/conversations/{conv.id}/messages/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 3)

    def test_soft_delete_conversation(self):
        self.client.force_authenticate(user=self.user1)
        conv = Conversation.objects.create(owner=self.user1, ai_model=self.free_model)
        response = self.client.delete(f'/api/conversations/{conv.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        conv.refresh_from_db()
        self.assertEqual(conv.status, Conversation.Status.DELETED)
        self.assertTrue(Conversation.objects.filter(id=conv.id).exists())

    def test_deleted_conversation_excluded_from_list(self):
        self.client.force_authenticate(user=self.user1)
        conv = Conversation.objects.create(owner=self.user1, ai_model=self.free_model, status='deleted')
        response = self.client.get('/api/conversations/')
        ids = [c['id'] for c in response.data['results']]
        self.assertNotIn(conv.id, ids)

    def test_patch_conversation_title(self):
        self.client.force_authenticate(user=self.user1)
        conv = Conversation.objects.create(owner=self.user1, ai_model=self.free_model, title='old')
        response = self.client.patch(f'/api/conversations/{conv.id}/', {'title': 'new title'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        conv.refresh_from_db()
        self.assertEqual(conv.title, 'new title')

    def test_send_message_with_attachment(self):
        self.client.force_authenticate(user=self.user1)
        conv = Conversation.objects.create(owner=self.user1, ai_model=self.free_model)
        uploaded = SimpleUploadedFile('note.txt', b'hello world', content_type='text/plain')
        response = self.client.post(
            f'/api/conversations/{conv.id}/messages/',
            {'content': 'See attached file', 'file': uploaded},
            format='multipart',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        message_id = response.data['user_message']['id']
        list_response = self.client.get(f'/api/messages/{message_id}/attachments/')
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_response.data['results']), 1)

    def test_free_user_daily_message_throttle(self):
        from unittest.mock import patch as mock_patch
        self.client.force_authenticate(user=self.user1)
        conv = Conversation.objects.create(owner=self.user1, ai_model=self.free_model)
        with mock_patch('conversations.throttles.DailyMessageThrottle.get_rate', return_value='2/day'):
            r1 = self.client.post(f'/api/conversations/{conv.id}/messages/', {'content': 'one'}, format='json')
            r2 = self.client.post(f'/api/conversations/{conv.id}/messages/', {'content': 'two'}, format='json')
            r3 = self.client.post(f'/api/conversations/{conv.id}/messages/', {'content': 'three'}, format='json')
        self.assertEqual(r1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r3.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_premium_user_bypasses_throttle(self):
        self.user1.subscription_type = 'premium'
        self.user1.save()
        self.client.force_authenticate(user=self.user1)
        conv = Conversation.objects.create(owner=self.user1, ai_model=self.premium_model)
        from unittest.mock import patch as mock_patch
        with mock_patch('conversations.throttles.DailyMessageThrottle.get_rate', return_value='1/day'):
            r1 = self.client.post(f'/api/conversations/{conv.id}/messages/', {'content': 'one'}, format='json')
            r2 = self.client.post(f'/api/conversations/{conv.id}/messages/', {'content': 'two'}, format='json')
        self.assertEqual(r1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r2.status_code, status.HTTP_201_CREATED)
