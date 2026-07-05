from django.test import TestCase
from django.urls import reverse
from tests.mixins import CreateRecruiterMixin, CreateCandidateMixin

class UserViewsTests(CreateRecruiterMixin, CreateCandidateMixin, TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.candidate = cls.create_candidate_for_test()
        cls.api_url_to_specific_user = reverse('user-detail', args=[cls.candidate.id])

class RegisteredUserFlowTests(UserViewsTests):
    # USER EXIST IN DB

    def test_user_access_own_info_without_login(self):
        response = self.client.get(self.api_url_to_specific_user)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('login', query={'next':self.api_url_to_specific_user}))

    def test_user_login_and_access_own_info(self):
        data = {
            'username': self.candidate.username,
            'password': self.candidate.password,
        }
        response = self.client.post(reverse('login'), data=data)
        self.assertEqual(response.status_code, 302)

        response = self.client.get(self.api_url_to_specific_user)
        self.assertContains(response, self.candidate.username)


class UnRegisteredUserFlowTests(UserViewsTests):
    # USER DOES NOT EXIST IN DB

    def setUp(self):
        # delete all objects
        User.objects.all().delete()

        self.data = {
            'username': self.candidate.username,
            'password': self.candidate.password,
        }

    def test_user_access_own_info_without_registration_and_login(self):

        # access info
        response = self.client.get(self.api_url_to_specific_user)

        # redirect login
        self.assertRedirects(response, reverse('login', query={'next':self.api_url_to_specific_user}))

        # try login
        response = self.client.post(reverse('login'), data=self.data)

        # redirect registration
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, expected_url=reverse('registration', query={'next':reverse('login')}))

        # try register
        response = self.client.post(reverse('registration'), data=self.data)

        # successful -> redirect to login
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, expected_url=reverse('login'))

    def test_unregistered_user_try_to_login(self):
        # try login
        response = self.client.post(reverse('login'), data=self.data)

        # redirect to registration
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, expected_url=reverse('registration', query={'next': reverse('login')}))

        # try register
        response = self.client.post(reverse('registration'), data=self.data)

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, expected_url=reverse('login'))


class UserRestrictionsTests(UserViewsTests, CreateRecruiterMixin):

    def test_update_user_role(self):

        data = {
            'role': 'Recruiter'
        }

        self.client.force_login(self.candidate)

        # user can't change own role
        response = self.client.patch(self.api_url_to_specific_user, data=data)
        self.assertEqual(response.status_code, 400)

    def test_user_try_access_other_user(self):
        recruiter = self.create_recruiter_for_test()
        api_url_to_recruiter = reverse('user-detail', args=[recruiter.id])

        self.client.force_login(self.candidate)
        response = self.client.get(api_url_to_recruiter)
        self.assertEqual(response.status_code, 400)

class NotAllowedMethodTests(UserViewsTests):
    def test_update_registration(self):
        response = self.client.put(reverse('registration'))
        self.assertEqual(response.status_code, 405)

        response = self.client.patch(reverse('registration'))
        self.assertEqual(response.status_code, 405)

    def test_delete_registration(self):
        response = self.client.delete(reverse('registration'))
        self.assertEqual(response.status_code, 405)

    def test_update_login(self):
        response = self.client.put(reverse('login'))
        self.assertEqual(response.status_code, 405)

        response = self.client.patch(reverse('login'))
        self.assertEqual(response.status_code, 405)

    def test_delete_login(self):
        response = self.client.delete(reverse('login'))
        self.assertEqual(response.status_code, 405)

    def test_update_logout(self):
        response = self.client.put(reverse('logout'))
        self.assertEqual(response.status_code, 405)

        response = self.client.patch(reverse('logout'))
        self.assertEqual(response.status_code, 405)

    def test_get_logout(self):
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 405)

    def test_delete_logout(self):
        response = self.client.delete(reverse('logout'))
        self.assertEqual(response.status_code, 405)