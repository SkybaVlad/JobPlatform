from django.test import TestCase

from tests.mixins import CreateRecruiterMixin, CreateCandidateMixin
from User.tests.base import get_user_detail_api_url


class PermittedUserActionsTests(CreateRecruiterMixin,
                                CreateCandidateMixin,
                                TestCase):
    pass

class NotPermittedUserActionsTests(CreateRecruiterMixin,
                                CreateCandidateMixin,
                                TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.candidate = cls.create_candidate_for_test()
        cls.api_url_to_candidate_info = get_user_detail_api_url(cls.candidate.id)
        cls.new_candidate = cls.create_candidate_for_test(
            username="NewCandidate",
            password="NewPassword"
        )
        cls.api_url_to_the_new_candidate_info = get_user_detail_api_url(cls.new_candidate.id)
        cls.recruiter = cls.create_recruiter_for_test()
        cls.api_url_to_recruiter_info = get_user_detail_api_url(cls.recruiter.id)

    def test_candidate_can_not_update_own_role(self):
        data = {
            'role': 'Recruiter'
        }
        self.client.force_login(self.candidate)
        response = self.client.patch(self.api_url_to_candidate_info, data=data)
        self.assertEqual(response.status_code, 403)

    def test_recruiter_can_not_update_own_role(self):
        data = {
            'role': 'Candidate'
        }
        self.client.force_login(self.recruiter)
        response = self.client.patch(self.api_url_to_recruiter_info, data=data)
        self.assertEqual(response.status_code, 403)

    def test_user_can_not_access_others_user_info(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_the_new_candidate_info)
        self.assertEqual(response.status_code, 403)

    def test_user_can_not_update_other_user_info(self):
        self.client.force_login(self.candidate)
        response = self.client.patch(self.api_url_to_the_new_candidate_info,data={})
        self.assertEqual(response.status_code, 403)

    def test_user_can_not_delete_other_user_info(self):
        self.client.force_login(self.candidate)
        response = self.client.delete(self.api_url_to_the_new_candidate_info)
        self.assertEqual(response.status_code, 403)