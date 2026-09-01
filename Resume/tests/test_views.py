from django.core.files.uploadedfile import SimpleUploadedFile

from rest_framework import status
from rest_framework.test import APITestCase

from Resume.models import Resume, resume_upload_to
from api_urls import build_api_url_to_all_user_resumes, build_api_url_to_specific_user_resume
from tests.base import FileStorageManagerForTests
from tests.helpers import create_candidate_for_test, generate_simple_uploaded_pdf_file, \
    configure_basic_groups_and_assign_permissions_to_groups, assign_user_to_group, \
    generate_simple_uploaded_docx_file, get_path_to_test_exe_file, get_content_in_bytes_from_file


class ResumeAPITests(FileStorageManagerForTests, APITestCase):
    api_url_to_all_user_resumes = build_api_url_to_all_user_resumes()

    @classmethod
    def setUpTestData(cls):
        configure_basic_groups_and_assign_permissions_to_groups()

        cls.candidate = create_candidate_for_test(
            username="TestCandidate"
        )
        assign_user_to_group(cls.candidate, group_name="Candidate")

    def setUp(self):
        super().setUp()
        self.client.force_authenticate(self.candidate)

    def test_candidate_creates_resume(self):
        file_name = 'Resume.pdf'
        pdf_file = generate_simple_uploaded_pdf_file(pdf_file_name=file_name)

        data = {
            'resume_file': pdf_file
        }

        response = self.client.post(self.api_url_to_all_user_resumes, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertIn('id', response.data)
        self.assertEqual(response.data['candidate'], self.candidate.id)
        self.assertEqual(response.data['resume_file'], resume_upload_to + file_name)

        resume = Resume.objects.get(id=response.data['id'])
        self.assertEqual(resume.candidate, self.candidate)
        self.assertEqual(resume.resume_file.name, resume_upload_to + file_name)

    def test_candidate_partly_updates_resume(self):
        resume = Resume.objects.create(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file(pdf_file_name='Resume.pdf')
        )

        file_name = "Resume.docx"
        new_resume_docx_file = generate_simple_uploaded_docx_file(docx_file_name=file_name)

        data_for_updating = {
            'resume_file': new_resume_docx_file
        }

        response = self.client.patch(
            path=build_api_url_to_specific_user_resume(resume_id=resume.id),
            data=data_for_updating
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        expected_returned_data = {
            'id': resume.id,
            'candidate': self.candidate.id,
            'resume_file': resume_upload_to + file_name
        }
        self.assertEqual(expected_returned_data, response.data)

        resume.refresh_from_db()
        self.assertEqual(resume.resume_file.name, resume_upload_to + file_name)

    def test_candidate_cannot_completely_updates_resume(self):
        resume = Resume.objects.create(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name='Resume.pdf'
            )
        )

        old_resume_file = resume.resume_file

        response = self.client.put(
            path=build_api_url_to_specific_user_resume(
                resume_id=resume.id
            ),
            data={}
        )

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        resume.refresh_from_db()
        self.assertEqual(resume.resume_file, old_resume_file)

    def test_candidate_gets_resumes(self):
        pdf_resume = Resume.objects.create(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name="Resume.pdf"
            )
        )

        docx_resume = Resume.objects.create(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_docx_file(
                docx_file_name="Resume.docx"
            )
        )

        response = self.client.get(self.api_url_to_all_user_resumes)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        expected_ids = {pdf_resume.id, docx_resume.id}
        returned_ids = {d['id'] for d in response.data}

        self.assertEqual(expected_ids, returned_ids)

    def test_candidate_gets_specific_resume(self):
        file_name = "Resume.pdf"
        pdf_resume = Resume.objects.create(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name=file_name
            )
        )

        response = self.client.get(
            path=build_api_url_to_specific_user_resume(
                resume_id=pdf_resume.id
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        expected_data = {
            'id': pdf_resume.id,
            'candidate': self.candidate.id,
            'resume_file': resume_upload_to + file_name
        }

        self.assertEqual(
            expected_data, response.data
        )

    def test_candidate_deletes_specific_resume(self):
        file_name = "Resume.pdf"
        pdf_resume = Resume.objects.create(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name=file_name
            )
        )

        response = self.client.delete(
            path=build_api_url_to_specific_user_resume(
                resume_id=pdf_resume.id
            )
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Resume.objects.filter(id=pdf_resume.id).exists())


class ResumeConstraintTests(FileStorageManagerForTests, APITestCase):
    api_url_to_all_user_resumes = build_api_url_to_all_user_resumes()

    @classmethod
    def setUpTestData(cls):
        configure_basic_groups_and_assign_permissions_to_groups()

        cls.candidate = create_candidate_for_test(
            username="CandidateName"
        )
        assign_user_to_group(cls.candidate, group_name="Candidate")

    def setUp(self):
        super().setUp()
        self.client.force_authenticate(self.candidate)

    def test_candidate_can_send_allowed_file_type(self):
        pdf_file = generate_simple_uploaded_pdf_file(
            pdf_file_name="Resume.pdf"
        )

        data = {
            'resume_file': pdf_file
        }

        response = self.client.post(
            path=self.api_url_to_all_user_resumes,
            data=data
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Resume.objects.filter(id=response.data['id']).exists())

    def test_candidate_cannot_view_not_own_resumes(self):
        main_candidate_resume = Resume.objects.create(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file(pdf_file_name="Resume.pdf")
        )

        another_candidate = create_candidate_for_test(username="Another Candidate")

        Resume.objects.create(
            candidate=another_candidate,
            resume_file=generate_simple_uploaded_pdf_file(pdf_file_name="Resume.pdf")
        )

        response = self.client.get(path=self.api_url_to_all_user_resumes)

        self.assertEqual(response.status_code, 200)
        expected_ids = {main_candidate_resume.id}
        returned_ids = {d['id'] for d in response.data}
        self.assertEqual(expected_ids, returned_ids)

    def test_candidate_cannot_send_resume_file_with_forbidden_extension(self):
        pdf_file = generate_simple_uploaded_pdf_file(pdf_file_name="Resume.pdf")
        pdf_file.name = "Resume.exe"

        data = {
            'resume_file': pdf_file
        }

        response = self.client.post(path=self.api_url_to_all_user_resumes, data=data)

        self.assertEqual(response.status_code, 400)
        self.assertIn('resume_file', response.data)
        self.assertFalse(Resume.objects.filter(candidate=self.candidate).exists())

    def test_candidate_cannot_send_resume_file_with_forbidden_content_type(self):
        pdf_file = generate_simple_uploaded_pdf_file(
            pdf_file_name="Resume.pdf"
        )
        pdf_file.content_type = "plain/text"

        data = {
            'resume_file': pdf_file
        }

        response = self.client.post(path=self.api_url_to_all_user_resumes, data=data)

        self.assertEqual(response.status_code, 400)
        self.assertIn('resume_file', response.data)
        self.assertFalse(Resume.objects.filter(candidate=self.candidate).exists())

    def test_candidate_cannot_send_resume_file_with_forbidden_content(self):
        pdf_file = generate_simple_uploaded_pdf_file(
            pdf_file_name="Resume.pdf",
            content=get_content_in_bytes_from_file(
                path_to_file=get_path_to_test_exe_file()
            )
        )

        data = {
            'resume_file': pdf_file
        }

        response = self.client.post(
            path=self.api_url_to_all_user_resumes,
            data=data
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('resume_file', response.data)
        self.assertFalse(Resume.objects.filter(candidate=self.candidate).exists())

    def test_candidate_cannot_provide_additional_data(self):
        resume_file=generate_simple_uploaded_pdf_file(pdf_file_name="Resume.pdf")

        data = {
            'candidate': self.candidate.id,
            'resume_file': resume_file
        }

        response = self.client.post(
            path=self.api_url_to_all_user_resumes,
            data=data
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('candidate', response.data)
        self.assertFalse(Resume.objects.filter(candidate=self.candidate).exists())

    def test_candidate_cannot_send_empty_file(self):
        file = SimpleUploadedFile(
            name="Resume.pdf",
            content=b"",
            content_type="application/pdf"
        )

        data = {
            'resume_file': file
        }

        response = self.client.post(
            path=self.api_url_to_all_user_resumes,
            data=data
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("resume_file", response.data)
        self.assertEqual(Resume.objects.count(), 0)