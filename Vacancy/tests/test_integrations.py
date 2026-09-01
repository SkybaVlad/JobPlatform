from Vacancy.models import Vacancy
from api_urls import build_api_url_to_specific_vacancy, \
    build_api_url_to_vacancies
from tests.helpers import create_company_for_test, \
    create_vacancy_for_test
from tests.base import RecruiterCandidateGroupsConfiguration

class VacancyIntegrationTests(RecruiterCandidateGroupsConfiguration):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.company = create_company_for_test(cls.recruiter)
        cls.vacancy = create_vacancy_for_test(cls.company)
        cls.api_url_to_all_vacancies = build_api_url_to_vacancies()
        cls.api_url_to_specific_vacancy = build_api_url_to_specific_vacancy(cls.vacancy.id)

    def test_recruiter_closed_vacancy_and_candidate_cant_access_it(self):
        vacancy_data = {
            'status': "Closed"
        }
        self.client.force_authenticate(self.recruiter)

        response = self.client.patch(path=self.api_url_to_specific_vacancy, data=vacancy_data)

        self.assertEqual(response.status_code, 200)
        self.vacancy.refresh_from_db()
        self.assertEqual(self.vacancy.status,vacancy_data['status'])

        self.client.force_authenticate(self.candidate)

        response = self.client.get(path=self.api_url_to_specific_vacancy)

        self.assertEqual(response.status_code, 404)
        self.assertIn("detail", response.data)

    def test_recruiter_archive_vacancy_and_candidate_cant_access_it(self):
        vacancy_data = {
            'status': 'Archived'
        }
        self.client.force_authenticate(self.recruiter)

        response = self.client.patch(path=self.api_url_to_specific_vacancy, data=vacancy_data)

        self.assertEqual(response.status_code, 200)
        self.vacancy.refresh_from_db()
        self.vacancy.status = vacancy_data['status']

        self.client.force_authenticate(self.candidate)

        response = self.client.get(path=self.api_url_to_specific_vacancy)

        self.assertEqual(response.status_code, 404)
        self.assertIn('detail', response.data)

    def test_recruiter_create_vacancy_and_candidate_can_access_it(self):

        vacancy_data = {
            'company': self.company.id,
            'vacancy_name': "TestVacancyName",
            'description': "TestVacancyDescription",
            'salary': None,
            'status': "Published",
            'deadline': None,
        }

        self.client.force_authenticate(self.recruiter)

        response = self.client.post(data=vacancy_data, path=self.api_url_to_all_vacancies, content_type="application/json")

        self.assertEqual(response.status_code, 201)
        self.assertTrue(Vacancy.objects.filter(vacancy_name=vacancy_data['vacancy_name']).exists())

        self.client.force_authenticate(self.candidate)

        response = self.client.get(path=build_api_url_to_specific_vacancy(response.data['id']))

        self.assertEqual(response.status_code, 200)

    def test_recruiter_update_vacancy_salary_and_user_can_see_new_salary(self):
        vacancy_data = {
            'salary': 10000
        }
        self.client.force_authenticate(self.recruiter)

        response = self.client.patch(path=self.api_url_to_specific_vacancy, data=vacancy_data)

        self.assertEqual(response.status_code, 200)
        self.vacancy.refresh_from_db()
        self.assertEqual(self.vacancy.salary, vacancy_data['salary'])

        self.client.force_authenticate(self.candidate)

        response = self.client.get(path=self.api_url_to_specific_vacancy)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['salary'], vacancy_data['salary'])

    def test_recruiter_delete_vacancy_and_user_cant_access_it(self):
        self.client.force_authenticate(self.recruiter)

        response = self.client.delete(path=self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 204)

        self.client.force_authenticate(self.candidate)

        response = self.client.get(path=self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 404)