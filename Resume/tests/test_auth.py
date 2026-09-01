from django.test import TestCase

from Resume.models import Resume
from api_urls import build_api_url_to_all_user_resumes, build_api_url_to_specific_user_resume
from tests.base import create_candidate_for_test, FileStorageManagerForTests
from tests.helpers import generate_simple_uploaded_pdf_file, generate_simple_uploaded_docx_file


class AnonymousUserTests(FileStorageManagerForTests, TestCase):
    api_url_to_all_user_resumes = build_api_url_to_all_user_resumes()

    def test_anonymous_user_cannot_create_resume(self):
        data = {
            'resume_file': generate_simple_uploaded_pdf_file(
                pdf_file_name="Resume.pdf"
            )
        }

        response = self.client.post(
            path=self.api_url_to_all_user_resumes,
            data=data,
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(Resume.objects.count(), 0)

    def test_anonymous_user_cannot_partly_update_resume(self):
        candidate = create_candidate_for_test(
            username="CandidateName",
        )

        candidate_resume = Resume.objects.create(
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name='Resume.pdf'
            ),
            candidate=candidate,
        )

        old_resume_file = candidate_resume.resume_file

        data_for_update = {
            'resume_file': generate_simple_uploaded_docx_file(
                docx_file_name='Resume.docx'
            )
        }

        response = self.client.patch(
            path=build_api_url_to_specific_user_resume(
                candidate_resume.id
            ),
            data=data_for_update
        )

        self.assertEqual(response.status_code, 401)

        candidate_resume.refresh_from_db()
        self.assertEqual(candidate_resume.resume_file, old_resume_file)

    def test_anonymous_user_cannot_delete_resume(self):
        candidate = create_candidate_for_test(
            username="CandidateName"
        )

        candidate_resume = Resume.objects.create(
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name='Resume.pdf'
            ),
            candidate=candidate,
        )

        response = self.client.delete(
            path=build_api_url_to_specific_user_resume(
                candidate_resume.id
            )
        )

        self.assertEqual(response.status_code, 401)
        self.assertTrue(Resume.objects.filter(id=candidate_resume.id).exists())