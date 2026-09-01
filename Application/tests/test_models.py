
from rest_framework.test import APITestCase

from Application.models import Application
from tests.base import FileStorageManagerForTests, RecruiterCandidateGroupsConfiguration
from tests.helpers import (create_vacancy_for_test, create_company_for_test, create_resume_for_test,
                           generate_simple_uploaded_pdf_file)


class InvalidInputTests(FileStorageManagerForTests,
                       RecruiterCandidateGroupsConfiguration,
                      APITestCase):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.company = create_company_for_test(cls.recruiter)
        cls.vacancy = create_vacancy_for_test(cls.company)

        cls.resume = create_resume_for_test(
            candidate=cls.candidate,
            resume_file=generate_simple_uploaded_pdf_file()
        )

    def setUp(self):
        self.application = Application.objects.create(
            candidate=self.candidate,
            resume=self.resume,
            vacancy=self.vacancy,
            status='Pending'
        )

    def test_application_will_be_deleted_if_candidate_is_deleted(self):
        self.candidate.delete()

        with self.assertRaises(Application.DoesNotExist):
            Application.objects.get(id=self.application.id)

    def test_application_will_be_deleted_if_vacancy_is_deleted(self):
        self.vacancy.delete()

        with self.assertRaises(Application.DoesNotExist):
            Application.objects.get(id=self.application.id)

    def test_application_will_be_deleted_if_resume_is_deleted(self):
        self.resume.delete()

        with self.assertRaises(Application.DoesNotExist):
            Application.objects.get(id=self.application.id)
