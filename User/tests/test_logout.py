from rest_framework import status
from rest_framework.test import APITestCase


from api_urls import build_api_url_to_logout
from tests.base import create_candidate_for_test
from tests.helpers import configure_basic_groups_and_assign_permissions_to_groups, assign_user_to_group


class LogoutAPITest(APITestCase):
    logout_url_api = build_api_url_to_logout()
    content_type = "application/json"

    @classmethod
    def setUpTestData(cls):
        configure_basic_groups_and_assign_permissions_to_groups()

        cls.candidate = create_candidate_for_test()
        assign_user_to_group(user=cls.candidate, group_name="Candidate")

    def test_user_logout(self):
        self.client.force_authenticate(self.candidate)

        response = self.client.post(path=self.logout_url_api,
                                    data={},
                                    content_type=self.content_type)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(response.cookies['access'].value, "")
        self.assertEqual(response.cookies['refresh'].value, "")

    def test_anonymous_user_cannot_log_out(self):
        response = self.client.post(
            path=self.logout_url_api,
            data={},
            content_type=self.content_type
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        # cookies are saved
        self.assertNotIn('access', response.cookies)
        self.assertNotIn('refresh', response.cookies)
