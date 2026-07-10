from django.test import TestCase
from User.models import User
from tests.base import ValidUsernamePasswordCredentials
from User.tests.base import get_register_api_url
from User import models as user_models

class RegistrationTests(ValidUsernamePasswordCredentials, TestCase):
    api_url_to_registration = get_register_api_url()

    def test_any_user_can_get_registration(self):
        response = self.client.get(self.api_url_to_registration)
        self.assertEqual(response.status_code, 200)

    def test_status_code_200_is_returned_if_candidate_provide_correct_credentials(self):
        data = self.credentials
        data['role'] = 'Candidate'
        response = self.client.post(self.api_url_to_registration, data=data)
        self.assertEqual(response.status_code, 200)

    def test_user_exist_in_db_after_successful_registration(self):
        data = self.credentials
        data['role'] = 'Candidate'
        self.client.post(self.api_url_to_registration, data=data)
        # after registration user exists in the db
        self.assertTrue(User.objects.get(username=data['username']).exists())

    def test_user_does_not_exist_in_db_if_user_do_not_provide_role(self):
        credentials = self.credentials
        credentials['role'] = None
        self.client.post(self.api_url_to_registration, data=credentials)
        self.assertFalse(user_models.User.objects.filter(username=credentials['username']).exists())

    def test_status_code_400_is_returned_if_candidate_provide_incorrect_credential(self):
        credentials = self.credentials
        credentials['role'] = None
        response = self.client.post(self.api_url_to_registration, data=credentials)
        self.assertEqual(response.status_code, 400)

    def test_user_info_returned_if_user_register_successfully(self):
        response = self.client.post(self.api_url_to_registration, data=self.credentials)
        self.assertIn('username', response.json())
        self.assertIn('role', response.json())

    def test_status_code_200_is_returned_if_user_registered_successfully(self):
        response = self.client.post(self.api_url_to_registration, data=self.credentials)
        self.assertEqual(response.status_code, 200)