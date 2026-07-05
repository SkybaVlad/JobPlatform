from Vacancy.tests.base import VacancyBaseTests
from Vacancy import models as vacancy_models

class VacancyTests(VacancyBaseTests):
    pass

class VacancyPermittedAccessTests(VacancyTests):
    # Candidate can access vacancy and vacancies
    def test_candidate_can_access_vacancy(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 200)

        response = self.client.get(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 200)

    # Recruiter can update vacancy info
    def test_recruiter_can_update_vacancy(self):
        old_vacancy_name = self.vacancy.vacancy_name
        new_vacancy_name = 'UpdatedVacancyName'
        data = {
            'vacancy_name': new_vacancy_name
        }
        self.client.force_login(self.recruiter)
        response = self.client.patch(self.api_url_to_specific_vacancy, data=data)
        self.assertEqual(response.status_code, 200)

    # Recruiter can create vacancy
    def test_recruiter_can_create_vacancy(self):
        data = {
            'company': self.company,
            'vacancy_name': 'NewVacancyName',
            'salary': None,
            'status': 'Published',
            'deadline': None
        }
        self.client.force_login(self.recruiter)
        response = self.client.post(
            self.api_url_to_vacancies, data=data)
        self.assertEqual(response.status_code, 201)

class VacancyNotPermittedAccessTests(VacancyTests):
    # Candidate can not create vacancy
    def test_candidate_can_not_create_vacancy(self):
        self.client.force_login(self.candidate)
        response = self.client.post(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 403)

    # Candidate can not delete vacancy
    def test_candidate_can_not_delete_vacancy(self):
        self.client.force_login(self.candidate)
        response = self.client.delete(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 403)

    # Candidate can not update vacancy info
    def test_candidate_can_not_update_vacancy(self):
        self.client.force_login(self.candidate)
        response = self.client.patch(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 403)

        response = self.client.put(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 403)

    # Recruiter can not check all vacancies
    def test_recruiter_can_not_check_vacancies(self):
        self.client.force_login(self.recruiter)
        response = self.client.get(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 403)