from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import LinkedAccount

User = get_user_model()


class RegistrationLoginTests(APITestCase):
    def test_register_new_user(self):
        url = '/api/auth/register/'
        payload = {
            'username': 'newuser', 'email': 'newuser@example.com',
            'password': 'StrongPass123', 'first_name': 'New',
        }
        response = self.client.post(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_login_with_username(self):
        User.objects.create_user(username='loginuser', email='l@example.com', password='StrongPass123')
        response = self.client.post(
            '/api/auth/login/', {'username': 'loginuser', 'password': 'StrongPass123'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_login_wrong_password_fails(self):
        User.objects.create_user(username='loginuser2', email='l2@example.com', password='StrongPass123')
        response = self.client.post(
            '/api/auth/login/', {'username': 'loginuser2', 'password': 'WrongPass'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ProfileTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='profileuser', email='p@example.com', password='StrongPass123')
        self.client.force_authenticate(user=self.user)

    def test_view_profile(self):
        response = self.client.get('/api/auth/profile/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'profileuser')

    def test_edit_profile(self):
        response = self.client.patch('/api/auth/profile/', {'first_name': 'Updated'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Updated')

    def test_profile_requires_authentication(self):
        self.client.force_authenticate(user=None)
        response = self.client.get('/api/auth/profile/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class AccountLinkingTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='owner', email='o@example.com', password='OwnerPass123')
        self.second = User.objects.create_user(username='second', email='s@example.com', password='SecondPass123')
        self.client.force_authenticate(user=self.owner)

    def test_link_account_with_valid_credentials(self):
        response = self.client.post(
            '/api/auth/account-link/', {'username': 'second', 'password': 'SecondPass123'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(LinkedAccount.objects.filter(owner=self.owner, linked_user=self.second).exists())

    def test_link_account_with_invalid_credentials_fails(self):
        response = self.client.post(
            '/api/auth/account-link/', {'username': 'second', 'password': 'WrongPassword'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_switch_to_linked_account(self):
        LinkedAccount.objects.create(owner=self.owner, linked_user=self.second)
        response = self.client.post('/api/auth/switch/', {'username': 'second'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['user']['username'], 'second')

    def test_switch_to_unlinked_account_fails(self):
        response = self.client.post('/api/auth/switch/', {'username': 'second'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_linked_accounts(self):
        LinkedAccount.objects.create(owner=self.owner, linked_user=self.second)
        response = self.client.get('/api/auth/accounts-linked/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
