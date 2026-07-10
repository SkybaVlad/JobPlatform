from django.test import TestCase
from django.urls import reverse
from tests.base import ValidUsernamePasswordCredentials
from tests.mixins import CreateCandidateMixin

class TestLogin(CreateCandidateMixin, ValidUsernamePasswordCredentials, TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.api_url_to_login = reverse('login')

    def test_successful_status_code_is_returned_if_registered_user_login_successfully(self):
        self.create_candidate_for_test(**self.credentials) # create user in db (simulate registration)
        response = self.client.post(self.api_url_to_login, data=self.credentials)
        self.assertTrue(response.status_code == 200)

    def test_redirect_status_code_is_returned_if_unregistered_user_try_to_login_with_correct_credentials(self):
        response = self.client.post(self.api_url_to_login, data=self.credentials)
        self.assertTrue(response.status_code == 401)

    def test_jwt_token_is_not_returned_if_unregistered_user_try_login(self):
        response = self.client.post(self.api_url_to_login, data=self.credentials)
        self.assertNotIn('access', response.json())
        self.assertNotIn('refresh', response.json())

    def test_jwt_token_returned_if_registered_user_provide_valid_credentials_for_login(self):
        self.create_candidate_for_test(**self.credentials)
        response = self.client.post(self.api_url_to_login, data=self.credentials)
        self.assertIn('access', response.json())
        self.assertIn('refresh', response.json())

    def test_status_code_400_is_returned_if_user_try_to_login_without_password(self):
        invalid_credentials = {
            "username": "TestUserName",
            "password": None
        }
        response = self.client.post(self.api_url_to_login, data=invalid_credentials)
        self.assertEqual(response.status_code, 400)

    def test_status_code_400_is_returned_if_user_try_to_login_without_username(self):
        invalid_credentials = {
            "username": None,
            "password": "TestUserPassword"
        }
        response = self.client.post(self.api_url_to_login, data=invalid_credentials)
        self.assertEqual(response.status_code, 400)