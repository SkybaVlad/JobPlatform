from django.test import TestCase
from django.urls import reverse
from Vacancy.tests.base import VacancyBaseTests

class VacancyAuthTests(VacancyBaseTests):
    pass

class VacancyAccessLoggedInUserTests(VacancyAuthTests):

    def test_access_vacancies_with_login(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 200)

    def test_access_specific_vacancy_with_login(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 200)

class VacancyAccessLoggedOutUserTests(VacancyAuthTests):
    def test_access_specific_vacancy_without_login(self):
        response = self.client.get(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, expected_url=reverse('login', query={'next':self.api_url_to_specific_vacancy}))

    def test_access_vacancies_without_login(self):
        response = self.client.get(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, expected_url=reverse('login', query={'next': self.api_url_to_vacancies}))
