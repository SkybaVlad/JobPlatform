from api_urls import build_api_url_to_user_detail
from tests.base import (create_candidate_for_test,
                        RecruiterCandidateGroupsConfiguration)


class NotPermittedUserActionsTests(RecruiterCandidateGroupsConfiguration):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.api_url_to_candidate_info = build_api_url_to_user_detail(cls.candidate.id)
        cls.api_url_to_recruiter_info = build_api_url_to_user_detail(cls.recruiter.id)

    def test_user_cannot_access_another_users_info(self):
        new_candidate = create_candidate_for_test(
            username="NewCandidate",
            password="NewPassword"
        )

        self.client.force_authenticate(self.candidate)
        response = self.client.get(path=build_api_url_to_user_detail(new_candidate.id))

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)

    def test_user_cannot_partly_update_another_users_info(self):
        new_candidate = create_candidate_for_test(
            username="NewCandidate",
            password="NewPassword"
        )
        data_for_updating = {
            "username": "NewUserName",
        }
        old_username = new_candidate.username

        self.client.force_authenticate(self.candidate)
        response = self.client.patch(path=build_api_url_to_user_detail(new_candidate.id),
                                     data=data_for_updating)

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)

        new_candidate.refresh_from_db()
        self.assertEqual(new_candidate.username, old_username)