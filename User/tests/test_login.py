from rest_framework import status
from rest_framework.test import APITestCase

from User.models import User
from tests.base import create_candidate_for_test
from api_urls import build_api_url_to_get_token_pair
from tests.helpers import configure_basic_groups_and_assign_permissions_to_groups


class AnonymousUserTests(APITestCase):
    api_url_to_obtain_token_pair = build_api_url_to_get_token_pair()
    credentials = {
        "username": "TestUserName",
        "password": "TestUserPassword"
    }
    content_type = "application/json"

    @classmethod
    def setUpTestData(cls):
        configure_basic_groups_and_assign_permissions_to_groups()

    def test_anonymous_user_login(self):
        User.objects.create_user(
            **self.credentials,
            role="Candidate"
        )

        api_url_to_login = build_api_url_to_get_token_pair()

        response = self.client.post(
            path=api_url_to_login,
            data=self.credentials,
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_user_provides_invalid_credentials_for_login(self):
        create_candidate_for_test(**self.credentials)

        invalid_credentials = {
            "username": "InvalidTestUserName",
            "password": "InvalidPassword"
        }

        response = self.client.post(path=self.api_url_to_obtain_token_pair,
                                    data=invalid_credentials,
                                    content_type=self.content_type)

        self.assertEqual(response.status_code, 401)
        self.assertNotIn('access', response.data)
        self.assertNotIn('refresh', response.data)