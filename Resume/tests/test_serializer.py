from django.test import TestCase

from Resume.models import Resume, resume_upload_to
from Resume.serializer import ResumeSerializer
from tests.base import FileStorageManagerForTests
from tests.helpers import generate_simple_uploaded_pdf_file, create_candidate_for_test


class ResumeSerializerTests(FileStorageManagerForTests, TestCase):

    def test_serializer_single_representation(self):
        candidate = create_candidate_for_test(
            username="CandidateName"
        )

        pdf_file_name = "Resume.pdf"
        resume = Resume.objects.create(
            candidate=candidate,
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name=pdf_file_name
            )
        )

        serializer = ResumeSerializer(instance=resume)

        expected_repr = {
            'id': resume.id,
            'candidate': candidate.id,
            'resume_file': resume_upload_to + pdf_file_name
        }

        self.assertEqual(expected_repr, serializer.data)