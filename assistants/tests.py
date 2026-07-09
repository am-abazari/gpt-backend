from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Assistant

User = get_user_model()


class AssistantTests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='a1', email='a1@example.com', password='Pass12345')
        self.user2 = User.objects.create_user(username='a2', email='a2@example.com', password='Pass12345')
        self.public_assistant = Assistant.objects.create(
            title='Public helper', system_prompt='Be helpful', is_public=True
        )
        self.private_assistant = Assistant.objects.create(
            title='Private one', system_prompt='Secret', is_public=False, created_by=self.user1
        )

    def test_create_private_assistant(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.post(
            '/api/assistants/',
            {'title': 'Translator', 'system_prompt': 'Translate text', 'is_public': False},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['created_by'], self.user1.id)

    def test_list_shows_public_and_own_only(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.get('/api/assistants/')
        titles = [a['title'] for a in response.data['results']]
        self.assertIn('Public helper', titles)
        self.assertNotIn('Private one', titles)

    def test_cannot_edit_others_private_assistant(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.patch(
            f'/api/assistants/{self.private_assistant.id}/', {'title': 'Hacked'}, format='json'
        )
        self.assertIn(response.status_code, (status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND))

    def test_owner_can_edit_own_assistant(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.patch(
            f'/api/assistants/{self.private_assistant.id}/', {'title': 'Updated'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
