from socket import send_fds

from Vacancy.tests.base import VacancyBaseTests, generate_vacancy_data, get_specific_vacancy_api_url


class VacancyIntegrationTests(VacancyBaseTests):
    def test_candidate_get_access_to_vacancies_and_specific_vacancy(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()),1)

        response = self.client.get(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.vacancy.vacancy_name, response.json())
        self.assertIn(self.vacancy.description, response.json())

    def test_recruiter_close_vacancy_and_user_try_to_access_it(self):
        data = {
            'status': "Closed"
        }
        self.client.force_login(self.recruiter)
        response = self.client.patch(self.api_url_to_specific_vacancy, data=data)
        self.assertEqual(response.status_code, 200)

        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 404)

    def test_recruiter_archive_vacancy_and_user_try_to_access_it(self):
        data = {
            'status': 'Archived'
        }
        self.client.force_login(self.recruiter)

        response = self.client.patch(self.api_url_to_specific_vacancy, data=data)
        self.assertEqual(response.status_code, 200)

        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 404)

    def test_recruiter_create_vacancy_and_user_access_it(self):

        vacancy_data = generate_vacancy_data(self.company)
        self.client.force_login(self.recruiter)

        response = self.client.post(self.api_url_to_vacancies, vacancy_data)
        self.assertEqual(response.status_code, 201)
        created_vacancy_id = response.json()['id']

        self.client.force_login(self.candidate)
        api_url_to_specific_vacancy = get_specific_vacancy_api_url(created_vacancy_id)
        response = self.client.get(api_url_to_specific_vacancy)

        self.assertEqual(response.status_code, 200)