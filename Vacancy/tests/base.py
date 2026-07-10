import datetime

from django.test import TestCase
from django.urls import reverse
from tests.mixins import CreateRecruiterMixin, CreateCandidateMixin, CreateCompanyMixin, CreateVacancyMixin
from Company import models as company_models

def get_vacancies_api_url():
    return reverse('vacancies')

def generate_vacancy_data(company, vacancy_name: str = 'NewVacancyName', status: str = 'Published', salary: int = None, deadline: datetime.datetime = None) -> dict:
    if not isinstance(company, company_models.Company):
        raise TypeError('Company must be of type Company model.')
    if not isinstance(vacancy_name, str):
        raise TypeError('Vacancy name must be of type str type.')
    if not isinstance(status, str):
        raise TypeError('Status must be of type str type.')
    if status not in ["Published", "Archived", "Closed"]:
        raise ValueError('Status must be one of this values "Published", "Archived" or "Closed".')
    if salary is not None:
        if not isinstance(salary, int):
            raise TypeError('Salary must be of type int type.')
        else:
            if salary < 0:
                raise ValueError('Salary must be greater than or equal to 0.')
    if deadline is not None:
        if not isinstance(deadline, datetime.datetime):
            raise TypeError('Deadline must be of type datetime.datetime type.')
    return  {
        'company': company,
        'vacancy_name': vacancy_name,
        'salary': salary,
        'status': status,
        'deadline': deadline,
    }

def get_specific_vacancy_api_url(vacancy_id: int):
    if not isinstance(vacancy_id, int):
        raise TypeError('Vacancy id must be an integer')
    if vacancy_id <= 0:
        raise ValueError('Vacancy id must positive number')
    return reverse('vacancy-detail', args=[vacancy_id])

class VacancyBaseTests(CreateCandidateMixin,
                        CreateRecruiterMixin,
                        CreateCompanyMixin,
                        CreateVacancyMixin,
                        TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.candidate = cls.create_candidate_for_test()
        cls.recruiter = cls.create_recruiter_for_test()
        cls.company = cls.create_company_for_test(cls.recruiter)
        cls.vacancy = cls.create_vacancy_for_test(cls.company)
        cls.api_url_to_vacancies = get_vacancies_api_url()
        cls.api_url_to_specific_vacancy = get_specific_vacancy_api_url(cls.vacancy.id)
        # cls.new_vacancy_data = {
        #     'company': cls.company,
        #     'vacancy_name': 'NewVacancyName',
        #     'salary': None,
        #     'status': 'Published',
        #     'deadline': None
        # }
