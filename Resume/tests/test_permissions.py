from rest_framework import status
from rest_framework.test import APITestCase

from Resume.models import Resume
from api_urls import build_api_url_to_all_user_resumes, build_api_url_to_specific_user_resume
from tests.base import (create_candidate_for_test,
                        create_recruiter_for_test,
                        configure_basic_groups_and_assign_permissions_to_groups,
                        assign_user_to_group,
                        FileStorageManagerForTests)
from tests.helpers import generate_simple_uploaded_docx_file, generate_simple_uploaded_pdf_file, create_resume_for_test


class NotPermittedRecruiterActionsTests(FileStorageManagerForTests, APITestCase):
    api_url_to_all_user_resumes = build_api_url_to_all_user_resumes()

    @classmethod
    def setUpTestData(cls):
        cls.recruiter = create_recruiter_for_test(
            username="RecruiterName"
        )

        configure_basic_groups_and_assign_permissions_to_groups()
        assign_user_to_group(cls.recruiter, group_name="Recruiter")

    def setUp(self):
        super().setUp()
        self.client.force_authenticate(self.recruiter)

    def test_recruiter_cannot_check_candidate_resumes(self):
        response = self.client.get(
            path=self.api_url_to_all_user_resumes
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

    def test_recruiter_cannot_check_specific_candidate_resume(self):
        candidate = create_candidate_for_test(
            username="Test Candidate",
        )
        assign_user_to_group(candidate, group_name="Candidate")

        resume = create_resume_for_test(
            candidate=candidate,
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name="Resume.pdf"
            )
        )

        response = self.client.get(
            path=build_api_url_to_specific_user_resume(resume.id)
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

    def test_recruiter_cannot_create_resume(self):
        data = {
            'resume_file': generate_simple_uploaded_pdf_file(
                pdf_file_name="Resume.pdf"
            )
        }

        response = self.client.post(
            self.api_url_to_all_user_resumes,
            data=data
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)
        self.assertEqual(Resume.objects.count(), 0)

    def test_recruiter_cannot_partly_update_specific_candidate_resume(self):
        candidate = create_candidate_for_test(
            username="Test Candidate",
        )
        assign_user_to_group(candidate, group_name="Candidate")

        resume = create_resume_for_test(
            candidate=candidate,
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name="Resume.pdf"
            )
        )

        data_for_updating = {
            'resume_file': generate_simple_uploaded_docx_file(
                docx_file_name="Resume.docx"
            )
        }

        old_resume_file = resume.resume_file

        response = self.client.patch(
            path=build_api_url_to_specific_user_resume(resume.id),
            data=data_for_updating
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

        resume.refresh_from_db()
        self.assertEqual(resume.resume_file, old_resume_file)

    def test_recruiter_cannot_delete_specific_candidate_resume(self):
        candidate = create_candidate_for_test(
            username="Test Candidate",
        )
        assign_user_to_group(candidate, group_name="Candidate")

        resume = create_resume_for_test(
            candidate=candidate,
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name="Resume.pdf"
            )
        )

        response = self.client.delete(
            path=build_api_url_to_specific_user_resume(resume.id)
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)
        self.assertTrue(Resume.objects.filter(id=resume.id).exists())

class NotPermittedCandidateActionsTests(FileStorageManagerForTests, APITestCase):
    api_url_to_all_user_resumes = build_api_url_to_all_user_resumes()

    @classmethod
    def setUpTestData(cls):
        configure_basic_groups_and_assign_permissions_to_groups()

        cls.first_candidate = create_candidate_for_test(
            username="FirstName"
        )
        cls.second_candidate = create_candidate_for_test(
            username="SecondName"
        )
        assign_user_to_group(cls.first_candidate, group_name="Candidate")
        assign_user_to_group(cls.second_candidate, group_name="Candidate")

    def test_candidate_cannot_check_not_own_specific_resume(self):
        pdf_resume_file = generate_simple_uploaded_pdf_file(
            pdf_file_name="Resume.pdf"
        )

        resume = Resume.objects.create(
            candidate=self.first_candidate,
            resume_file=pdf_resume_file,
        )

        self.client.force_authenticate(self.second_candidate)

        response = self.client.get(
            path=build_api_url_to_specific_user_resume(resume.id)
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

    def test_candidate_cannot_partly_update_not_own_resume(self):
        first_candidate_resume = Resume.objects.create(
            candidate=self.first_candidate,
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name="Resume.pdf"
            )
        )

        old_resume_file = first_candidate_resume.resume_file

        data_for_updating = {
            'resume_file': generate_simple_uploaded_docx_file(
                docx_file_name="Resume.docx"
            )
        }

        self.client.force_authenticate(self.second_candidate)

        response = self.client.patch(
            path=build_api_url_to_specific_user_resume(resume_id=first_candidate_resume.id),
            data=data_for_updating
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

        first_candidate_resume.refresh_from_db()
        self.assertEqual(first_candidate_resume.resume_file, old_resume_file)

    def test_candidate_cannot_delete_not_own_resume(self):
        first_candidate_resume = Resume.objects.create(
            candidate=self.first_candidate,
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name="Resume.pdf"
            )
        )

        self.client.force_authenticate(self.second_candidate)

        response = self.client.delete(
            path=build_api_url_to_specific_user_resume(
                resume_id=first_candidate_resume.id
            )
        )

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)
        self.assertTrue(Resume.objects.filter(id=first_candidate_resume.id).exists())