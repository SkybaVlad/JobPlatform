from rest_framework import status
from rest_framework.test import APITestCase

from tests.base import FileStorageManagerForTests, RecruiterCandidateGroupsConfiguration
from api_urls import build_api_url_to_specific_vacancy_applications, build_api_url_to_user_applications, \
    build_api_url_to_withdraw_specific_application, build_api_url_to_user_specific_application, \
    build_api_url_to_specific_vacancy_application
from tests.helpers import create_company_for_test, create_vacancy_for_test, create_resume_for_test, \
    generate_simple_uploaded_pdf_file, create_application_for_test


class AnonymousUserTests(FileStorageManagerForTests,
                          RecruiterCandidateGroupsConfiguration,
                          APITestCase):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.company = create_company_for_test(
            recruiter=cls.recruiter,
            company_name="TestCompanyName"
        )

        cls.vacancy = create_vacancy_for_test(
            company=cls.company,
            vacancy_name="Developer",
            salary=10000
        )

        cls.resume = create_resume_for_test(
            candidate=cls.candidate,
            resume_file=generate_simple_uploaded_pdf_file()
        )

        cls.application = create_application_for_test(
            candidate=cls.candidate,
            vacancy=cls.vacancy,
            resume=cls.resume,
            status="Pending"
        )

    def test_user_cannot_send_application(self):
        response = self.client.post(
            path=build_api_url_to_specific_vacancy_applications(
                vacancy_id=self.vacancy.id
            ),
            data={},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_cannot_check_own_applications(self):
        response = self.client.get(
            path=build_api_url_to_user_applications(
                user_id=self.candidate.id
            )
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_cannot_check_own_specific_application(self):
        response = self.client.get(
            path=build_api_url_to_user_specific_application(
                application_id=self.application.id,
                user_id=self.candidate.id
            )
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_cannot_partly_update_own_application(self):
        response = self.client.patch(
            path=build_api_url_to_user_specific_application(
                user_id=self.candidate.id,
                application_id=self.application.id
            ),
            data={},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_cannot_withdraw_own_application(self):
        response = self.client.post(
            path=build_api_url_to_withdraw_specific_application(
                vacancy_id=self.vacancy.id,
                application_id=self.application.id
            )
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_cannot_check_vacancy_applications(self):
        response = self.client.get(
            path=build_api_url_to_specific_vacancy_applications(
                vacancy_id=self.vacancy.id
            )
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_recruiter_can_not_check_specific_vacancy_application(self):
        response = self.client.get(
            path=build_api_url_to_specific_vacancy_application(
                application_id=self.application.id,
                vacancy_id=self.vacancy.id
            )
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
