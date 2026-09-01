from django.test import TestCase

from Resume.models import Resume, resume_upload_to
from tests.helpers import create_candidate_for_test, generate_simple_uploaded_pdf_file
from tests.base import FileStorageManagerForTests


class ResumeModelTests(FileStorageManagerForTests, TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.candidate = create_candidate_for_test(
            username="CandidateName"
        )
        cls.pdf_filename = "Resume.pdf"
        cls.pdf_file = generate_simple_uploaded_pdf_file(pdf_file_name=cls.pdf_filename)

    def test_cascade_deletion_if_candidate_is_deleted(self):
        candidate_resume = Resume.objects.create(
            resume_file=self.pdf_file,
            candidate=self.candidate
        )

        self.candidate.delete()
        self.assertFalse(Resume.objects.filter(id=candidate_resume.id).exists())

    def test_created_resume_has_correct_name_in_db(self):
        created_resume = Resume.objects.create(
            resume_file=self.pdf_file,
            candidate=self.candidate
        )

        self.assertEqual(created_resume.resume_file.name, resume_upload_to + self.pdf_filename)

    def test_created_resume_file_exists_in_storage(self):
        resume = Resume.objects.create(
            resume_file=self.pdf_file,
            candidate=self.candidate
        )
        relative_path = resume_upload_to + '/' + self.pdf_file.name

        self.assertTrue(resume.resume_file.storage.exists(relative_path))