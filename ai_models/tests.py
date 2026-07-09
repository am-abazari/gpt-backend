from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import AIModel

User = get_user_model()


class AIModelTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='u1', email='u1@example.com', password='Pass12345')
        self.admin = User.objects.create_superuser(username='admin1', email='admin1@example.com', password='Pass12345')
        self.model = AIModel.objects.create(name='GPT-3.5', provider='OpenAI')

    def test_list_models_authenticated(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/models/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_regular_user_cannot_create_model(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/models/', {'name': 'GPT-4', 'provider': 'OpenAI'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_superuser_can_create_model(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post('/api/models/', {'name': 'GPT-4', 'provider': 'OpenAI'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
