import datetime

from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework.test import APITestCase

from api_urls import build_api_url_to_user_detail
from tests.helpers import get_tokens_for_user, create_candidate_for_test, \
    configure_basic_groups_and_assign_permissions_to_groups, assign_user_to_group


class InValidJWTTests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        configure_basic_groups_and_assign_permissions_to_groups()
        cls.candidate = create_candidate_for_test()
        assign_user_to_group(cls.candidate, "Candidate")

    def test_requests_with_expired_access_token_will_be_rejected(self):
        tokens = get_tokens_for_user(self.candidate)
        access_token = AccessToken(tokens['access'])

        access_token.set_exp(
            lifetime=datetime.timedelta(days=-1)
        )

        # encode token to get new payload
        expired_token = str(access_token)

        headers = {
            "Authorization": f"Bearer {expired_token}",
        }

        response = self.client.get(
            path=build_api_url_to_user_detail(
                self.candidate.id
            ),
            headers=headers
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)