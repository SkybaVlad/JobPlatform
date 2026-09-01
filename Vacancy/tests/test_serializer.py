import datetime

import unittest

from rest_framework.exceptions import ValidationError
from rest_framework.test import APITestCase

from Vacancy.serializer import VacancySerializer, deadline_is_less_than_now
from tests.helpers import create_recruiter_for_test, create_company_for_test, create_vacancy_for_test


class VacancySerializerTests(APITestCase):
    repr_fields = {'id', 'company', 'description', 'salary', 'status', 'vacancy_name', 'deadline', 'posted_at'}

    @classmethod
    def setUpTestData(cls):
        cls.recruiter = create_recruiter_for_test(username="TestRecruiter",
                                                  password="TestPassword",
                                                  role="Recruiter")
        cls.company = create_company_for_test(recruiter=cls.recruiter,
                                              company_name="TestCompany",
                                              description="Test Company Description")

    def test_single_vacancy_representation(self):
        provided_data = {
            'company': self.company,
            'vacancy_name': "Developer",
            'description': "Vacancy description",
            'salary': 10000,
            'status': "Published",
            'deadline': datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1)
        }
        vacancy = create_vacancy_for_test(**provided_data)
        serializer = VacancySerializer(instance=vacancy)

        result = serializer.data

        self.assertEqual(set(result), self.repr_fields)
        self.assertEqual(result['id'], vacancy.id)
        self.assertEqual(result['company'], self.company.id)
        self.assertEqual(result['vacancy_name'], provided_data['vacancy_name'])
        self.assertEqual(result['description'], provided_data['description'])
        self.assertEqual(result['salary'], provided_data['salary'])
        self.assertEqual(result['status'], provided_data['status'])
        self.assertEqual(result['deadline'], provided_data['deadline'].isoformat())
        self.assertIn('posted_at', result)

class HelperFunctionsTests(unittest.TestCase):
    def test_deadline_is_less_than_now(self):
        deadline = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=1)
        with self.assertRaises(ValidationError):
            deadline_is_less_than_now(deadline)

    def test_is_greater_than_now(self):
        deadline = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1)
        self.assertEqual(deadline_is_less_than_now(deadline), None)
