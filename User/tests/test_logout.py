from django.test import TestCase
from django.urls import reverse

from tests.mixins import CreateCandidateMixin

class LogoutTest(CreateCandidateMixin, TestCase):

    def test_logout_user_that_logged_in(self):
        # create in db
        candidate = self.create_candidate_for_test()

        self.client.force_login(candidate)

        response = self.client.post(reverse('logout'))

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('login'))