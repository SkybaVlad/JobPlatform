from django.test import TestCase

class VacancyViewTests(TestCase):
    def test_access_vacancies_and_specific_vacancy(self):
        response = self.client.get(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 200)

        response = self.client.get(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 200)

    def test_recruiter_create_vacancy_and_user_access_it(self):

        data = {}
        self.client.force_login(self.recruiter)
        response = self.client.post(self.api_url_to_vacancies, data)
        created_vacancy_id = response.json()['id']

        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_vacancies)

        self.assertEqual(response.status_code, 200)
        self.assertIn(created_vacancy_id, map(lambda x: x['id'], response.json()))

    def test_recruiter_delete_vacancy_and_user_try_access_it(self):

        deleted_vacancy_id = self.vacancy.id

        self.client.force_login(self.recruiter)
        response = self.client.delete(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 204)

        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(deleted_vacancy_id, map(lambda x: x['id'], response.json()))

    def test_recruiter_update_vacancy_and_user_access_it(self):
        pass