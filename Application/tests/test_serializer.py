from django.test import TestCase

from Application.serializer import VacancyApplicationSerializer
from tests.base import FileStorageManagerForTests
from tests.helpers import create_vacancy_for_test, create_company_for_test, create_recruiter_for_test, \
    create_application_for_test, create_candidate_for_test, create_resume_for_test, generate_simple_uploaded_pdf_file


class ApplicationSerializerTests(FileStorageManagerForTests, TestCase):
    def test_representation(self):
        recruiter = create_recruiter_for_test(
            username="TestRecruiterName",
        )
        candidate = create_candidate_for_test(
            username="TestCandidateName",
        )
        company = create_company_for_test(
            recruiter=recruiter,
            company_name="TestCompanyName",
        )
        vacancy = create_vacancy_for_test(
            company=company,
            vacancy_name="TestVacancyName",
        )
        resume = create_resume_for_test(
            candidate=candidate,
            resume_file=generate_simple_uploaded_pdf_file(
                pdf_file_name="Resume.pdf"
            )
        )

        application = create_application_for_test(
            candidate=candidate,
            vacancy=vacancy,
            resume=resume,
            status="Pending"
        )

        serializer = VacancyApplicationSerializer(instance=application)

        expected = {
            'id': application.id,
            'candidate': candidate.id,
            'vacancy': vacancy.id,
            'resume': resume.id,
            'status': "Pending",
        }

        returned = serializer.data
        self.assertIn('posted_at', returned)

        returned.pop('posted_at')
        self.assertEqual(returned, expected)