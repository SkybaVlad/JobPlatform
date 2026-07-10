from Vacancy.tests.base import VacancyBaseTests, get_specific_vacancy_api_url, generate_vacancy_data
from Vacancy import models as vacancy_models

class VacancyViewTests(VacancyBaseTests):

    def test_candidate_try_to_access_vacancies(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 200)

    def test_candidate_try_to_access_specific_vacancy(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 200)

    def test_recruiter_delete_vacancy_and_user_try_access_it(self):

        deleted_vacancy_id = self.vacancy.id

        self.client.force_login(self.recruiter)
        response = self.client.delete(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 204)

        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(deleted_vacancy_id, map(lambda x: x['id'], response.json()))

        response = self.client.get(self.api_url_to_specific_vacancy)
        # 404 Not Found
        self.assertEqual(response.status_code, 404)

    def test_recruiter_update_vacancy_and_user_access_it(self):
        pass

    def test_candidate_try_access_archived_vacancy(self):
        vacancy_data = generate_vacancy_data(self.company, status="Archived")

        vacancy = vacancy_models.Vacancy.objects.create(**vacancy_data)
        api_url_to_specific_vacancy = get_specific_vacancy_api_url(vacancy.id)

        self.client.force_login(self.candidate)
        response = self.client.get(api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 404)

    def test_vacancy_name_and_description_are_returned_when_candidate_access_vacancy(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_specific_vacancy)
        self.assertIn(self.vacancy.vacancy_name, response.json())
        self.assertIn(self.vacancy.description, response.json())

    def test_vacancy_info_is_returned_when_recruiter_create_it(self):

        vacancy_data = generate_vacancy_data(self.company)

        self.client.force_login(self.recruiter)
        response = self.client.post(self.api_url_to_vacancies, vacancy_data)

        self.assertEqual(response.status_code, 201)
        self.assertIn('company', response.json())
        self.assertIn('vacancy_name', response.json())
        self.assertIn('salary', response.json())
        self.assertIn('status', response.json())
        self.assertIn('deadline', response.json())
        self.assertIn('id', response.json())