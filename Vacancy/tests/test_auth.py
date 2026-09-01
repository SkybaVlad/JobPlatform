from rest_framework.test import APITestCase

from Vacancy.models import Vacancy
from api_urls import build_api_url_to_vacancies, build_api_url_to_specific_vacancy
from tests.helpers import create_recruiter_for_test, create_vacancy_for_test, \
    create_company_for_test, configure_basic_groups_and_assign_permissions_to_groups, assign_user_to_group

class AnonymousUserCompanyTests(APITestCase):
    api_url_to_vacancies = build_api_url_to_vacancies()

    @classmethod
    def setUpTestData(cls):
        cls.recruiter = create_recruiter_for_test()
        configure_basic_groups_and_assign_permissions_to_groups()
        assign_user_to_group(cls.recruiter, group_name="Recruiter")

        cls.company = create_company_for_test(cls.recruiter)

    def test_user_cant_get_access_to_specific_vacancy(self):
        vacancy = create_vacancy_for_test(self.company)
        api_url_to_specific_vacancy = build_api_url_to_specific_vacancy(vacancy.id)
        response = self.client.get(path=api_url_to_specific_vacancy)

        self.assertEqual(response.status_code, 401)
        self.assertIn('detail', response.data)

    def test_user_cant_get_access_to_vacancies(self):
        response = self.client.get(path=self.api_url_to_vacancies)

        self.assertEqual(response.status_code, 401)
        self.assertIn('detail', response.data)

    def test_user_cant_partly_modify_vacancy(self):
        vacancy = create_vacancy_for_test(self.company)
        api_url_to_specific_vacancy = build_api_url_to_specific_vacancy(vacancy.id)
        data = {
            'salary': 20000
        }
        old_salary = vacancy.salary
        response = self.client.patch(path=api_url_to_specific_vacancy, data=data)

        self.assertEqual(response.status_code, 401)
        self.assertIn('detail', response.data)
        vacancy.refresh_from_db()
        self.assertEqual(vacancy.salary, old_salary)

    def test_user_cant_completely_modify_vacancy(self):
        vacancy = create_vacancy_for_test(self.company)
        vacancy_data_before_updating = {
            'company': self.company,
            'salary': vacancy.salary,
            'description': vacancy.description,
            'status': vacancy.status,
            'deadline': vacancy.deadline,
        }

        api_url_to_specific_vacancy = build_api_url_to_specific_vacancy(vacancy.id)
        new_company = create_company_for_test(self.recruiter, company_name="Technology")

        data = {
            'company': new_company.id,
            'salary': 20000,
            'description': 'New description',
            'status': 'Closed',
            'deadline': None
        }

        response = self.client.put(path=api_url_to_specific_vacancy, data=data, content_type="application/json")

        self.assertEqual(response.status_code, 401)
        self.assertIn('detail', response.data)
        vacancy.refresh_from_db()
        self.assertEqual(vacancy.company, vacancy_data_before_updating['company'])
        self.assertEqual(vacancy.salary, vacancy_data_before_updating['salary'])
        self.assertEqual(vacancy.description, vacancy_data_before_updating['description'])
        self.assertEqual(vacancy.status, vacancy_data_before_updating['status'])
        self.assertEqual(vacancy.deadline, vacancy_data_before_updating['deadline'])

    def test_user_cant_delete_vacancy(self):
        vacancy = create_vacancy_for_test(self.company)
        api_url_to_specific_vacancy = build_api_url_to_specific_vacancy(vacancy.id)
        response = self.client.delete(path=api_url_to_specific_vacancy)

        self.assertEqual(response.status_code, 401)
        self.assertIn('detail', response.data)
        self.assertTrue(Vacancy.objects.filter(id=vacancy.id).exists())

    def test_user_cant_create_vacancy(self):
        data = {
            'company': self.company,
            'vacancy_name': "Developer",
            'description': "Developer description",
            'salary': 10000,
        }
        response = self.client.post(path=self.api_url_to_vacancies, data=data)

        self.assertEqual(response.status_code, 401)
        self.assertIn('detail', response.data)
        self.assertEqual(Vacancy.objects.count(), 0)
