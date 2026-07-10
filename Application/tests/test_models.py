from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from Application.tests.base import get_filename_resume_pdf, get_filename_resume_doc, get_filename_resume_docx, generate_test_file_object, get_vacancy_applications_api_url
from tests.mixins import CreateApplicationMixin, CreateResumeMixin, CreateCandidateMixin, CreateVacancyMixin, CreateRecruiterMixin, CreateCompanyMixin
from Application import models as application_models

@override_settings(MEDIA_ROOT="TEST_MEDIA_ROOT")
class ApplicationModelTests(CreateVacancyMixin,
                        CreateResumeMixin,
                        CreateApplicationMixin,
                        CreateCandidateMixin,
                        CreateCompanyMixin,
                        CreateRecruiterMixin,
                        TestCase):
    pass

class InvalidInputTests(ApplicationModelTests):

    @classmethod
    def setUpTestData(cls):
        cls.resume_filename_pdf = get_filename_resume_pdf()
        cls.resume_file_pdf = generate_test_file_object(cls.resume_filename_pdf)
        cls.candidate = cls.create_candidate_for_test()
        cls.recruiter = cls.create_recruiter_for_test()
        cls.resume = cls.create_resume_for_test(cls.candidate, cls.resume_file_pdf)
        cls.company = cls.create_company_for_test(cls.recruiter)
        cls.vacancy = cls.create_vacancy_for_test(cls.company)

    def test_create_application_without_vacancy(self):
        with self.assertRaises(ValidationError):
            self.create_application_for_test(
                candidate=self.candidate,
                resume=self.resume,
                vacancy=None
            )

    def test_create_application_without_candidate(self):
        with self.assertRaises(ValidationError):
            self.create_application_for_test(
                candidate=None,
                resume=self.resume,
                vacancy=self.vacancy
            )

    def test_create_application_without_resume(self):
        with self.assertRaises(ValidationError):
            self.create_application_for_test(
                candidate=self.candidate,
                resume=None,
                vacancy=self.vacancy
            )

    def test_create_application_with_incorrect_status(self):
        with self.assertRaises(ValidationError):
            self.create_application_for_test(
                candidate=self.candidate,
                resume=self.resume,
                vacancy=self.vacancy,
                status='Approved'
            )

class ApplicationValidInputResumeTests(ApplicationModelTests):

    @classmethod
    def setUpTestData(cls):
        cls.candidate_that_has_pdf_resume = cls.create_candidate_for_test(
            username="TestCandidateResumePDF",
        )
        cls.candidate_that_has_doc_resume = cls.create_candidate_for_test(
            username="TestCandidateResumeDOC"
        )
        cls.candidate_that_has_docx_resume = cls.create_candidate_for_test(
            username="TestCandidateResumeDOCX"
        )
        cls.resume_pdf = cls.create_resume_for_test(cls.candidate_that_has_pdf_resume, get_filename_resume_pdf())
        cls.resume_doc = cls.create_resume_for_test(cls.candidate_that_has_doc_resume, get_filename_resume_doc())
        cls.resume_docx = cls.create_resume_for_test(cls.candidate_that_has_docx_resume, get_filename_resume_docx())
        cls.recruiter = cls.create_recruiter_for_test()
        cls.company = cls.create_company_for_test(cls.recruiter)
        cls.vacancy = cls.create_vacancy_for_test(cls.company)
        cls.api_url_to_vacancy_applications = get_vacancy_applications_api_url(vacancy_id=cls.vacancy.id)

    def test_can_apply_application_with_pdf_resume(self):
        self.create_application_for_test(
            candidate=self.candidate_that_has_pdf_resume,
            vacancy=self.vacancy,
            resume=self.resume_pdf
        )
        self.assertTrue(application_models.Application.objects.filter(candidate=self.candidate_that_has_pdf_resume).exists())

    def test_can_apply_application_with_doc_resume(self):
        self.create_application_for_test(
            candidate=self.candidate_that_has_doc_resume,
            vacancy=self.vacancy,
            resume=self.resume_doc
        )
        self.assertTrue(
            application_models.Application.objects.filter(candidate=self.candidate_that_has_doc_resume).exists())

    def test_can_apply_application_with_docx_resume(self):
        self.create_application_for_test(
            candidate=self.candidate_that_has_docx_resume,
            vacancy=self.vacancy,
            resume=self.resume_docx
        )
        self.assertTrue(
            application_models.Application.objects.filter(candidate=self.candidate_that_has_docx_resume).exists())

class ApplicationInValidInputResumeTests(ApplicationModelTests):
    def test_create_application_without_resume(self):
        # Integrity error
        pass

    def test_create_application_without_candidate(self):
        pass

    def test_create_application_without_vacancy(self):
        pass

    def test_create_application_with_not_existing_vacancy(self):
        pass

    def test_create_application_with_not_existing_candidate(self):
        pass

    def test_create_application_with_not_existing_resume(self):
        pass