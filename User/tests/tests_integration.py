from django.test import TestCase
from tests.base import ValidUsernamePasswordCredentials
from tests.mixins import CreateCandidateMixin
from User.tests.base import get_login_api_url, get_logout_api_url, get_register_api_url, get_user_detail_api_url

class UserIntegrationViewsTests(ValidUsernamePasswordCredentials,
                     TestCase):
    login_api_url = get_login_api_url()
    logout_api_url = get_logout_api_url()
    api_url_to_registration = get_register_api_url()

class RegisteredUserFlowTests(CreateCandidateMixin,
                              UserIntegrationViewsTests):
    # USER EXIST IN DB
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.candidate = cls.create_candidate_for_test(**cls.credentials) # create in db
        cls.api_url_to_specific_user = get_user_detail_api_url(user_id=cls.candidate.id)

    def test_registered_user_provide_valid_credentials_to_login_and_after_try_to_access_own_info(self):

        response = self.client.post(self.login_api_url, data=self.credentials)
        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.json())
        self.assertIn('refresh', response.json())

        response = self.client.get(self.api_url_to_specific_user)
        self.assertEqual(response.status_code, 200)
        self.assertIn("username", response.json())
        self.assertIn("role", response.json())

    def test_logged_user_try_to_logout_and_after_that_log_in_again(self):

        self.client.force_login(self.candidate)

        response = self.client.post(self.logout_api_url)
        self.assertEqual(response.status_code, 204)

        response = self.client.post(self.login_api_url, data=self.credentials)
        self.assertEqual(response.status_code, 200)

    def test_logged_user_try_to_logout_and_after_try_to_access_own_info(self):
        self.client.force_login(self.candidate)
        response = self.client.post(self.logout_api_url)
        self.assertEqual(response.status_code, 200)

        response = self.client.get(self.api_url_to_specific_user)
        self.assertEqual(response.status_code, 401)

    def test_logged_user_try_to_logout_and_after_try_to_logout_again(self):
        self.client.force_login(self.candidate)

        response = self.client.post(self.logout_api_url)
        self.assertEqual(response.status_code, 200)

        response = self.client.post(self.logout_api_url)
        self.assertEqual(response.status_code, 401)

class UnRegisteredUserFlowTests(UserIntegrationViewsTests):
    # USER DOES NOT EXIST IN DB

    def test_unregistered_user_try_to_access_user_info(self):

        # random user id, we want to test that unregistered user doesn't be able to access it
        api_url_to_specific_user = get_user_detail_api_url(user_id=1)

        response = self.client.get(api_url_to_specific_user)
        self.assertEqual(response.status_code, 401)

        # try login
        response = self.client.post(self.login_api_url, data=self.credentials)
        self.assertEqual(response.status_code, 401)

        # try register
        response = self.client.post(self.api_url_to_registration, data=self.credentials)
        self.assertEqual(response.status_code, 201)

    def test_unregistered_user_try_to_register_and_login(self):
        response = self.client.post(self.api_url_to_registration, data=self.credentials)
        self.assertEqual(response.status_code, 201)

        response =self.client.post(get_login_api_url(), data=self.credentials)
        self.assertEqual(response.status_code, 200)