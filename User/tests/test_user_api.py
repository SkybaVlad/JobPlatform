from rest_framework.test import APITestCase
from rest_framework import status

from User.models import User
from api_urls import build_api_url_to_user_detail
from tests.helpers import configure_basic_groups_and_assign_permissions_to_groups


class UserAPITests(APITestCase):
    credentials = {
        "username": "TestUserName",
        "password": "TestUserPassword"
    }

    @classmethod
    def setUpTestData(cls):
        configure_basic_groups_and_assign_permissions_to_groups()

    def test_user_gets_own_info(self):
        user = User.objects.create_user(
            **self.credentials,
            role="Candidate"
        )

        api_url_to_user_info = build_api_url_to_user_detail(user_id=user.id)
        self.client.force_authenticate(user)

        response = self.client.get(
            path=api_url_to_user_info
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(response.data['username'], self.credentials['username'])
        self.assertEqual(response.data['role'], "Candidate")

    def test_user_partly_updates_info(self):
        user = User.objects.create_user(
            **self.credentials,
            role="Candidate"
        )

        api_url_to_user_info = build_api_url_to_user_detail(user_id=user.id)
        data = {
            'username': "NewUserName"
        }
        self.client.force_authenticate(user)

        response = self.client.patch(
            path=api_url_to_user_info,
            data=data
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        user.refresh_from_db()
        self.assertEqual(user.username, data['username'])

        self.assertEqual(response.data['username'], data['username'])

    def test_user_cannot_completely_update_info(self):
        user = User.objects.create_user(
            **self.credentials,
            role="Candidate"
        )
        old_user_info = {
            "id": user.id,
            "username": user.username,
            "role": user.role,
        }

        api_url_to_user_info = build_api_url_to_user_detail(user_id=user.id)
        self.client.force_authenticate(user)

        response = self.client.put(
            path=api_url_to_user_info,
            data={}
        )

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        user.refresh_from_db()
        data_after_update = {
            "id": user.id,
            "username": user.username,
            "role": user.role,
        }

        self.assertEqual(old_user_info, data_after_update)

    def test_user_cannot_delete_own_info(self):
        user = User.objects.create_user(
            **self.credentials,
            role="Candidate"
        )

        api_url_to_user_info = build_api_url_to_user_detail(user_id=user.id)
        self.client.force_authenticate(user)

        response = self.client.delete(
            path=api_url_to_user_info
        )

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertTrue(User.objects.filter(id=user.id).exists())

    def test_user_cannot_update_own_role(self):
        user = User.objects.create_user(
            **self.credentials,
            role="Candidate"
        )
        old_user_role = user.role

        data = {
            "role": "Recruiter"
        }

        self.client.force_authenticate(user)

        response = self.client.patch(
            path=build_api_url_to_user_detail(user_id=user.id),
            data=data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("role", response.data)

        user.refresh_from_db()
        self.assertEqual(user.role, old_user_role)
