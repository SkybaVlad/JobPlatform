from django.test import TestCase
from django.urls import reverse
from User.tests.base import get_logout_api_url, get_login_api_url, get_register_api_url, get_user_detail_api_url
from tests.base import ValidUsernamePasswordCredentials
from tests.mixins import CreateRecruiterMixin, CreateCandidateMixin


class UserViewTests(ValidUsernamePasswordCredentials,
                    TestCase):
    api_url_to_registration = get_register_api_url()
    login_api_url = get_login_api_url()
    logout_api_url = get_logout_api_url()

class RegisteredUserViewTests(UserViewTests,
                              CreateCandidateMixin):

    @classmethod
    def setUpTestData(cls):
        cls.candidate = cls.create_candidate_for_test(**cls.credentials)

    def test_user_try_to_access_own_info_without_login(self):
        response = self.client.get(get_user_detail_api_url(user_id=self.candidate.id))
        self.assertEqual(response.status_code, 401)

    def test_user_try_to_logout(self):
        response = self.client.get(self.logout_api_url)
        self.assertEqual(response.status_code, 401)

    def test_logged_user_try_to_login_again(self):
        self.client.force_login(self.candidate)
        response = self.client.post(self.login_api_url, data=self.credentials)
        self.assertEqual(response.status_code, 200)


class UnregisteredUserViewTests(UserViewTests):

    def test_unregistered_user_try_to_login(self):
        response = self.client.post(self.login_api_url, data=self.credentials)
        self.assertEqual(response.status_code, 401)

    def test_unregistered_user_try_to_logout(self):
        response = self.client.post(self.logout_api_url)
        self.assertEqual(response.status_code, 401)

    def test_unregistered_user_try_to_register(self):
        response = self.client.post(self.api_url_to_registration, data=self.credentials)
        self.assertEqual(response.status_code, 201)
        self.assertIn('username', response.json())
        self.assertIn('role', response.json())

class NotAllowedMethodTests(UserViewTests):
    def test_update_registration(self):
        response = self.client.put(self.api_url_to_registration)
        self.assertEqual(response.status_code, 405)

        response = self.client.patch(self.api_url_to_registration)
        self.assertEqual(response.status_code, 405)

    def test_delete_registration(self):
        response = self.client.delete(self.api_url_to_registration)
        self.assertEqual(response.status_code, 405)

    def test_update_login(self):
        response = self.client.put(self.login_api_url)
        self.assertEqual(response.status_code, 405)

        response = self.client.patch(self.login_api_url)
        self.assertEqual(response.status_code, 405)

    def test_delete_login(self):
        response = self.client.delete(self.login_api_url)
        self.assertEqual(response.status_code, 405)

    def test_update_logout(self):
        response = self.client.put(self.logout_api_url)
        self.assertEqual(response.status_code, 405)

        response = self.client.patch(self.logout_api_url)
        self.assertEqual(response.status_code, 405)

    def test_get_logout(self):
        response = self.client.get(self.logout_api_url)
        self.assertEqual(response.status_code, 405)

    def test_delete_logout(self):
        response = self.client.delete(self.logout_api_url)
        self.assertEqual(response.status_code, 405)