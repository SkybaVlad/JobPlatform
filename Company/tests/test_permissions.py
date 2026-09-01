from Company.models import Company
from api_urls import build_api_url_to_specific_company, build_api_url_to_companies
from tests.base import create_recruiter_for_test, \
    assign_user_to_group, RecruiterCandidateGroupsConfiguration
from tests.helpers import create_company_for_test


class CompanyNotPermittedUserTests(RecruiterCandidateGroupsConfiguration):
    api_url_to_companies = build_api_url_to_companies()

    # Candidate can not create company
    def test_candidate_cant_create_company(self):
        data = {
            'company_name': 'TestCompanyName',
            'description': 'TestCompanyDescription'
        }
        self.client.force_authenticate(self.candidate)

        response = self.client.post(path=self.api_url_to_companies, data=data)

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)
        self.assertEqual(Company.objects.count(), 0)

    # Candidate can not update company info
    def test_candidate_cant_partly_update_company_info(self):
        company = create_company_for_test(self.recruiter)
        company_data = {
            'company_name': company.company_name,
            'description': company.description,
            'recruiter': self.recruiter
        }
        api_url_to_specific_company = build_api_url_to_specific_company(company.id)
        data = {
            'company_name': 'UpdatedTestCompanyName',
        }

        self.client.force_authenticate(self.candidate)
        response = self.client.patch(path=api_url_to_specific_company, data=data)

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)
        company.refresh_from_db()
        self.assertEqual(company.description, company_data['description'])
        self.assertEqual(company.company_name, company_data['company_name'])
        self.assertEqual(company.recruiter, company_data['recruiter'])

    def test_candidate_cant_completely_update_company_info(self):
        company = create_company_for_test(self.recruiter)
        company_data = {
            'company_name': company.company_name,
            'description': company.description,
            'recruiter': self.recruiter
        }
        api_url_to_specific_company = build_api_url_to_specific_company(company.id)
        data = {
            'company_name': 'UpdatedTestCompanyName',
            'description': 'UpdatedTestCompanyDescription'
        }

        self.client.force_authenticate(self.candidate)
        response = self.client.put(path=api_url_to_specific_company, data=data)

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)
        company.refresh_from_db()
        self.assertEqual(company.description, company_data['description'])
        self.assertEqual(company.company_name, company_data['company_name'])
        self.assertEqual(company.recruiter, company_data['recruiter'])

    # Candidate can not delete company
    def test_candidate_cant_delete_company_created_by_recruiter(self):
        company = create_company_for_test(self.recruiter)
        api_url_to_specific_company = build_api_url_to_specific_company(company.id)

        self.client.force_authenticate(self.candidate)
        response = self.client.delete(path=api_url_to_specific_company)

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)
        self.assertTrue(Company.objects.filter(id=company.id).exists())

    # Recruiter can not edit company that was created by another recruiter
    def test_recruiter_cant_partly_edit_another_recruiter_company(self):
        company = create_company_for_test(self.recruiter)
        company_data = {
            'company_name': company.company_name,
            'description': company.description,
            'recruiter': self.recruiter
        }
        api_url_to_specific_company = build_api_url_to_specific_company(company.id)

        new_recruiter = create_recruiter_for_test(
            username="NewTestRecruiter"
        )
        assign_user_to_group(new_recruiter, group_name="Recruiter")
        data = {
            'company_name': 'UpdatedTestCompanyName',
        }

        self.client.force_authenticate(new_recruiter)

        response = self.client.patch(path=api_url_to_specific_company, data=data)

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)
        company.refresh_from_db()
        self.assertEqual(company.description, company_data['description'])
        self.assertEqual(company.company_name, company_data['company_name'])
        self.assertEqual(company.recruiter, company_data['recruiter'])

    def test_recruiter_cant_completely_edit_another_recruiter_company(self):
        company = create_company_for_test(self.recruiter)
        company_data = {
            'company_name': company.company_name,
            'description': company.description,
            'recruiter': self.recruiter
        }
        api_url_to_specific_company = build_api_url_to_specific_company(company.id)

        new_recruiter = create_recruiter_for_test(
            username="NewTestRecruiter"
        )
        assign_user_to_group(new_recruiter, group_name="Recruiter")

        data = {
            'company_name': 'UpdatedTestCompanyName',
            'description': 'UpdatedTestCompanyDescription'
        }
        self.client.force_authenticate(new_recruiter)

        response = self.client.put(path=api_url_to_specific_company, data=data)

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)
        company.refresh_from_db()
        self.assertEqual(company.description, company_data['description'])
        self.assertEqual(company.company_name, company_data['company_name'])
        self.assertEqual(company.recruiter, company_data['recruiter'])

    # Recruiter can not delete company info posted by another recruiter
    def test_recruiter_can_not_delete_another_recruiter_company(self):
        company = create_company_for_test(self.recruiter)
        api_url_to_specific_company = build_api_url_to_specific_company(company.id)
        new_recruiter = create_recruiter_for_test(
            username="NewTestRecruiter"
        )
        assign_user_to_group(new_recruiter, group_name="Recruiter")
        self.client.force_authenticate(new_recruiter)

        response = self.client.delete(path=api_url_to_specific_company)

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)
        self.assertTrue(Company.objects.filter(id=company.id).exists())