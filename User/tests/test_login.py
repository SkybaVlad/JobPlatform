from django.test import TestCase
from django.urls import reverse
from tests.mixins import CreateCandidateMixin

class TestLogin(CreateCandidateMixin, TestCase):
    # login function should just create jwt for authenticated user or
    # redirect to /register/ if such user does not exist
    @classmethod
    def setUpTestData(cls):
        cls.api_url_to_login = reverse('login')
        cls.candidate = cls.create_candidate_for_test()

    def test_get_login(self):
        response = self.client.get(self.api_url_to_login)
        self.assertEqual(response.status_code, 200)

    def test_login_user_that_registered(self):

        credentials = {
            'username': self.candidate.username,
            'password': self.candidate.password
        }

        response = self.client.post(self.api_url_to_login, data=credentials)

        # check whether jwt was created
        self.assertIn('access_token', response.json())
        self.assertIn('refresh_token', response.json())

    def test_login_user_that_not_registered(self):

        credentials = {
            'username': 'RandomName',
            'password': 'RandomPassword',
        }

        response = self.client.post(self.api_url_to_login, data=credentials)

        self.assertRedirects(response, expected_url=reverse('registration', query={'next': reverse('login')}), status_code=302)
        self.assertNotIn('access_token', response.json())
        self.assertNotIn('refresh_token', response.json())