from django.test import TestCase
from rest_framework import serializers

from Company.serializer import CompanySerializer
from tests.helpers import create_company_for_test, create_recruiter_for_test


class CompanySerializerTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.recruiter = create_recruiter_for_test()

    def test_company_serializer_output_single_company(self):
        company = create_company_for_test(recruiter=self.recruiter)
        serializer = CompanySerializer(instance=company)

        expected_data = {
            'id': company.id,
            'company_name': company.company_name,
            'description': company.description,
            'recruiter': company.recruiter.id,
        }

        returned_data = serializer.data

        self.assertEqual(expected_data, returned_data)


    def test_company_serializer_output_multiple_companies(self):
        first_company = create_company_for_test(recruiter=self.recruiter, company_name="First Company")
        second_company = create_company_for_test(recruiter=self.recruiter, company_name="Second Company")

        expected_output = [
            {
                'id': first_company.id,
                'company_name': first_company.company_name,
                'description': first_company.description,
                'recruiter': first_company.recruiter_id,
            },
            {
                'id': second_company.id,
                'company_name': second_company.company_name,
                'description': second_company.description,
                'recruiter': second_company.recruiter_id,
            }
        ]

        serializer = CompanySerializer([first_company, second_company], many=True)
        self.assertEqual(expected_output, serializer.data)

    def test_company_serializer_validation_rejects_unknown_fields(self):
        unknown_fields = {'address' : "Address",
                          'id': 1,
                          'recruiter_id': self.recruiter.id,
                          'salary': 10000}

        for unknown_field in unknown_fields:
            data = {
                'company_name': "Company Name",
                'description': "Description",
                'recruiter': self.recruiter.id,
                unknown_field: unknown_fields[unknown_field]
            }

            serializer = CompanySerializer(data=data)
            with self.assertRaises(serializers.ValidationError):
                serializer.is_valid(raise_exception=True)
            self.assertIn(unknown_field, serializer.errors)
