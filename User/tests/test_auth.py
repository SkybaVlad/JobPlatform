from django.test import TestCase
from django.urls import reverse


class AuthTests(TestCase):
    # User can not log out if he does not log in
    def test_logout_without_login(self):
        response = self.client.post(reverse('logout'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('login'))
