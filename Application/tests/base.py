from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from tests.mixins import CreateRecruiterMixin, CreateCandidateMixin, CreateCompanyMixin, CreateVacancyMixin, CreateApplicationMixin, CreateResumeMixin

def get_vacancy_applications_api_url(vacancy_id):
    if not isinstance(vacancy_id, int):
        raise TypeError('vacancy_id must be an integer')
    if vacancy_id <= 0:
        raise ValueError('vacancy_id must be positive')
    return reverse('vacancy-applications', args=[vacancy_id])

def get_withdraw_application_api_url(vacancy_id: int, application_id: int):
    if not isinstance(vacancy_id, int):
        raise TypeError('vacancy_id must be an integer')
    if vacancy_id <= 0:
        raise ValueError('vacancy_id must be positive')
    if not isinstance(application_id, int):
        raise TypeError('application_id must be an integer')
    if application_id <= 0:
        raise ValueError('application_id must be positive')
    return reverse('withdraw-application', args=[vacancy_id, application_id])

def get_all_candidate_applications_api_url(candidate_id):
    if not isinstance(candidate_id, int):
        raise TypeError('candidate_id must be an integer')
    if candidate_id <= 0:
        raise ValueError('candidate_id must be positive')
    return reverse('all-candidate-applications', args=[candidate_id])

def get_candidate_application_for_recruiter_api_url(vacancy_id: int, application_id: int):
    """.../vacancies/vacancy_id/applications/application_id/"""
    if not isinstance(vacancy_id, int):
        raise TypeError('vacancy_id must be an integer')
    if vacancy_id <= 0:
        raise ValueError('vacancy_id must be positive')
    if not isinstance(application_id, int):
        raise TypeError('application_id must be an integer')
    if application_id <= 0:
        raise ValueError('application_id must be positive')
    return reverse('application-detail', args=[vacancy_id, application_id])

def get_candidate_application_detail_api_url(candidate_id, application_id):
    """/users/user_id/applications/application_id"""
    if not isinstance(candidate_id, int):
        raise TypeError('candidate_id must be an integer')
    if candidate_id <= 0:
        raise ValueError('candidate_id must be positive')
    if not isinstance(application_id, int):
        raise TypeError('application_id must be an integer')
    if application_id <= 0:
        raise ValueError('application_id must be positive')
    return reverse('candidate-application-detail', args=[candidate_id, application_id])

def get_filename_resume_pdf():
    pass

def get_filename_resume_doc():
    pass

def get_filename_resume_docx():
    pass

def generate_test_file_object(filename: str, content: bytes=b"content"):
    if not isinstance(filename, str):
        raise TypeError('filename must be a string')
    if filename == '':
        raise ValueError('filename cannot be an empty string')
    return SimpleUploadedFile(filename, content)

class ApplicationBaseTests(CreateRecruiterMixin,
                                 CreateCandidateMixin,
                                 CreateCompanyMixin,
                                 CreateVacancyMixin,
                                 CreateApplicationMixin,
                                 CreateResumeMixin,
                                 TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.recruiter = cls.create_recruiter_for_test()
        cls.candidate = cls.create_candidate_for_test()
        cls.company = cls.create_company_for_test(cls.recruiter)
        cls.vacancy = cls.create_vacancy_for_test(cls.company)
        cls.resume_file = generate_test_file_object(get)
        cls.resume = cls.create_resume_for_test(cls.candidate, cls.resume_file)
        cls.application = cls.create_application_for_test(cls.recruiter, cls.vacancy, cls.resume)
        cls.api_url_to_applications_of_specific_vacancy = get_vacancy_applications_api_url(vacancy_id=cls.vacancy.id)
        cls.api_url_to_specific_candidate_application = get_candidate_application_detail_api_url(cls.candidate.id, cls.application.id)
        cls.api_url_withdraw_application = get_withdraw_application_api_url(cls.vacancy.id, cls.application.id)
        cls.api_url_to_all_candidate_applications = get_all_candidate_applications_api_url(cls.candidate.id)
