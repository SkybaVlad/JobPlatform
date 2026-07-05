from django.test import TestCase
from django.urls import reverse
from User.models import User

class RegistrationTests(TestCase):
    def test_get_registration(self):
        response = self.client.get(reverse('registration'))
        self.assertEqual(response.status_code, 200)

    def test_pass_registration(self):

        data = {
            'username': 'TestUser',
            'role': 'Candidate'
        }

        response = self.client.post(reverse('registration'), data=data)

        # after registration user exists in the db
        self.assertTrue(User.objects.get(username=data['username']).exists())
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, expected_url=reverse('login'))