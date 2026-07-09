from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import SubscriptionPlan

User = get_user_model()


class SubscriptionTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='s1', email='s1@example.com', password='Pass12345')
        self.free_plan = SubscriptionPlan.objects.create(
            name='Free', plan_type='free', price=0, daily_message_quota=50
        )
        self.premium_plan = SubscriptionPlan.objects.create(
            name='Premium', plan_type='premium', price=100000, daily_message_quota=None
        )
        self.client.force_authenticate(user=self.user)

    def test_status_for_free_user(self):
        response = self.client.get('/api/subscription/status/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['subscription_type'], 'free')
        self.assertEqual(response.data['daily_message_quota'], 50)

    def test_list_plans(self):
        response = self.client.get('/api/subscription/plans/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)

    def test_purchase_upgrades_user(self):
        response = self.client.post('/api/subscription/purchase/', {'plan_id': self.premium_plan.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.subscription_type, 'premium')

    def test_purchase_invalid_plan_fails(self):
        response = self.client.post('/api/subscription/purchase/', {'plan_id': 9999}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
