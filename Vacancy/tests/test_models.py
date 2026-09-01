import datetime
from django.test import TestCase
from django.core.exceptions import ValidationError

from Vacancy.models import Vacancy
from tests.helpers import create_recruiter_for_test, create_company_for_test, create_vacancy_for_test


class VacancyModelTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.recruiter = create_recruiter_for_test()
        cls.company = create_company_for_test(cls.recruiter)

    def test_vacancy_cascade_relationship_to_company(self):
        vacancy = create_vacancy_for_test(company=self.company)
        vacancy_id = vacancy.id

        self.company.delete()
        self.assertFalse(Vacancy.objects.filter(id=vacancy_id).exists())

    def test_maximum_vacancy_name_length_is_30(self):
        vacancy_data = {
            'company': self.company,
            'vacancy_name': "Developer Engineer Master Python SQL",
            'description': "Vacancy Description",
            'salary': 1000,
            'status': "Published",
            'deadline': datetime.datetime.now() + datetime.timedelta(days=1)
        }

        with self.assertRaises(ValidationError):
            Vacancy.objects.create(**vacancy_data)

    def minimum_vacancy_name_length_is_2(self):
        vacancy_data = {
            'company': self.company,
            'vacancy_name': "D",
            'description': "Vacancy Description",
            'salary': 1000,
            'status': "Published",
            'deadline': datetime.datetime.now() + datetime.timedelta(days=1)
        }

        with self.assertRaises(ValidationError):
            Vacancy.objects.create(**vacancy_data)

    def test_blank_description(self):
        vacancy_data = {
            'company': self.company,
            'vacancy_name': "Developer",
            'description': "",
            'salary': 1000,
            'status': "Published",
            'deadline': datetime.datetime.now() + datetime.timedelta(days=1)
        }

        vacancy = Vacancy.objects.create(**vacancy_data)
        self.assertEqual(vacancy.description, vacancy_data['description'])

    def test_null_salary(self):
        vacancy_data = {
            'company': self.company,
            'vacancy_name': "Developer",
            'description': "",
            'salary': None,
            'status': "Published",
            'deadline': datetime.datetime.now() + datetime.timedelta(days=1)
        }

        vacancy = Vacancy.objects.create(**vacancy_data)
        self.assertEqual(vacancy.salary, vacancy_data['salary'])

    def test_default_vacancy_status_is_published(self):
        vacancy_data = {
            'company': self.company,
            'vacancy_name': "Developer",
            'description': "",
            'salary': None,
            'deadline': datetime.datetime.now() + datetime.timedelta(days=1)
        }

        vacancy = Vacancy.objects.create(**vacancy_data)
        self.assertEqual(vacancy.status, "Published")

    def test_blank_deadline(self):
        vacancy_data = {
            'company': self.company,
            'vacancy_name': "Developer",
            'description': "",
            'salary': None,
            'deadline': None
        }

        vacancy = Vacancy.objects.create(**vacancy_data)
        self.assertEqual(vacancy.deadline, vacancy_data['deadline'])