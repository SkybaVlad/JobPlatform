from rest_framework import status
from rest_framework.test import APITestCase

from User.models import User
from api_urls import build_api_url_to_registration
from tests.base import configure_basic_groups_and_assign_permissions_to_groups


class RegistrationApiTests(APITestCase):
    credentials = {
        "username": "TestUserName",
        "password": "TestUserPassword"
    }

    api_url_to_registration = build_api_url_to_registration()

    @classmethod
    def setUpTestData(cls):
        configure_basic_groups_and_assign_permissions_to_groups()

    def test_user_registration(self):
        self.credentials['role'] = "Candidate"

        response = self.client.post(
            path=self.api_url_to_registration,
            data=self.credentials,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertEqual(response.data['username'], self.credentials['username'])
        self.assertEqual(response.data['role'], self.credentials['role'])

        user = User.objects.get(id=response.data['id'])

        self.assertTrue(user.groups.filter(name=self.credentials['role']).exists())
        self.assertEqual(user.username, self.credentials['username'])
        self.assertEqual(user.role, self.credentials['role'])

    def test_user_can_choose_recruiter_role(self):
        self.credentials['role'] = "Recruiter"

        response = self.client.post(
            path=self.api_url_to_registration,
            data=self.credentials,
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(id=response.data['id'])
        self.assertEqual(user.role, self.credentials['role'])

    def test_user_can_choose_candidate_role(self):
        self.credentials['role'] = "Candidate"

        response = self.client.post(
            path=self.api_url_to_registration,
            data=self.credentials,
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(id=response.data['id'])
        self.assertEqual(user.role, self.credentials['role'])


class IncorrectDataTests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        configure_basic_groups_and_assign_permissions_to_groups()

    def test_user_cannot_provide_incorrect_role(self):
        credentials = {
            "username": "TestUserName",
            "password": "TestUserPassword",
            "role": "Incorrect"
        }

        response = self.client.post(
            path=build_api_url_to_registration(),
            data=credentials,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('role', response.data)
        self.assertFalse(User.objects.filter(username=credentials['username']).exists())

    def test_user_cannot_provide_additional_data(self):
        credentials = {
            "username": "TestUserName",
            "password": "TestUserPassword",
            "role": "Recruiter",
            "email": "test_email@gmail.com"
        }

        response = self.client.post(
            path=build_api_url_to_registration(),
            data=credentials,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)
        self.assertFalse(User.objects.filter(username=credentials['username']).exists())

    def test_user_provides_duplicate_username(self):
        credentials = {
            "username": "TestUserName",
            "password": "TestUserPassword",
            "role": "Candidate"
        }

        user = User.objects.create_user(**credentials)
        old_user_id = user.id

        credentials_with_duplicate_name = {
            "username": credentials['username'],
            "password": "NewTestUserPassword",
            "role": "Candidate"
        }

        response = self.client.post(
            path=build_api_url_to_registration(),
            data=credentials_with_duplicate_name,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('username', response.data)

        self.assertEqual(User.objects.filter(username=credentials_with_duplicate_name['username']).count(), 1)
        user.refresh_from_db()
        self.assertEqual(user.id, old_user_id)

    def test_user_cannot_provide_blank_username(self):
        credentials = {
            "username": "",
            "password": "TestUserPassword",
            "role": "Candidate"
        }

        response = self.client.post(
            path=build_api_url_to_registration(),
            data=credentials,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("username", response.data)
        self.assertFalse(User.objects.filter(username=credentials['username']).exists())

    def test_user_cannot_provide_blank_password(self):
        credentials = {
            "username": "TestUserName",
            "password": "",
            "role": "Candidate"
        }

        response = self.client.post(
            path=build_api_url_to_registration(),
            data=credentials,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)
        self.assertFalse(User.objects.filter(username=credentials['username']).exists())

    def test_user_cannot_provide_blank_role(self):
        credentials = {
            "username": "TestUserName",
            "password": "TestUserPassword",
            "role": ""
        }

        response = self.client.post(
            path=build_api_url_to_registration(),
            data=credentials,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("role", response.data)
        self.assertFalse(User.objects.filter(username=credentials['username']).exists())