from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from ai_models.models import AIModel
from conversations.models import Conversation

from .models import Project

User = get_user_model()


class ProjectTests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='p1', email='p1@example.com', password='Pass12345')
        self.user2 = User.objects.create_user(username='p2', email='p2@example.com', password='Pass12345')
        self.project = Project.objects.create(title='My Project', owner=self.user1)
        self.ai_model = AIModel.objects.create(name='GPT-3.5', provider='OpenAI')

    def test_create_project(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.post('/api/projects/', {'title': 'New Project'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_user_cannot_see_others_projects(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.get('/api/projects/')
        ids = [p['id'] for p in response.data['results']]
        self.assertNotIn(self.project.id, ids)

    def test_user_cannot_access_others_project_detail(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.get(f'/api/projects/{self.project.id}/')
        self.assertIn(response.status_code, (status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND))

    def test_delete_project_cascades_conversations(self):
        conv = Conversation.objects.create(
            title='Conv1', owner=self.user1, project=self.project, ai_model=self.ai_model
        )
        self.client.force_authenticate(user=self.user1)
        response = self.client.delete(f'/api/projects/{self.project.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Project.objects.filter(id=self.project.id).exists())
        self.assertFalse(Conversation.objects.filter(id=conv.id).exists())

    def test_list_conversations_of_project(self):
        Conversation.objects.create(
            title='Conv1', owner=self.user1, project=self.project, ai_model=self.ai_model
        )
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(f'/api/projects/{self.project.id}/conversations/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
