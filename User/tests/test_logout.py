from django.test import TestCase
from User.tests.base import get_logout_api_url
from tests.mixins import CreateCandidateMixin

class LogoutTest(CreateCandidateMixin, TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.candidate = cls.create_candidate_for_test()
        cls.logout_url_api = get_logout_api_url()

    def test_status_code_204_is_returned_if_user_logout_successfully(self):
        self.client.force_login(self.candidate)
        response = self.client.post(self.logout_url_api)
        self.assertEqual(response.status_code, 204)

    def test_status_code_401_is_returned_if_logout_user_try_to_logout(self):
        response = self.client.post(self.logout_url_api)
        self.assertEqual(response.status_code, 401)
