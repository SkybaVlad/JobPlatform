from django.test import SimpleTestCase
from django.core.exceptions import ValidationError
from Company.models import validate_company_name_content, validate_length

class CompanyModelValidatorsTests(SimpleTestCase):
    def test_validate_invalid_company_name_lengths(self):
        company_names = [
            "",
            "A"
        ]
        for company_name in company_names:
            with self.assertRaises(ValidationError):
                validate_length(value=company_name)

    def test_validate_invalid_company_names_that_start_or_end_with_whitespace(self):
        company_names_with_invalid_spaces = [
            " A",
            "B  ",
            "   X   ",
            " A B ",
            "   P Y   ",
            " A        Z",
            "   O K   "
        ]

        for company_name in company_names_with_invalid_spaces:
            with self.assertRaises(ValidationError):
                validate_company_name_content(company_name=company_name)

    def test_validate_invalid_company_names_with_invalid_symbols(self):
        invalid_company_names = [
            "A!lpha C@orp",
            "B#eta L$td",
            "G%amma H^oldings",
            "D&elta E*nterprises",
            "O(mega V)entures",
            "N+ova S=olutions",
            "P{rime T}ech",
            "Q[uantum S|ystems",
            "R~ocket M`edia",
            "S;park I:ndustries",
            "T<itan G/roup",
            "U?nity N,etworks",
            "V.ision D-evelopers",
            "W_inner C+onsulting",
            "X=cel P!artners",
            "Y@onder F#oods",
            "Z$enith R%etail",
            "M^etro B&uilders",
            "L*unar O(ptics",
            "K)arma J{unction"
        ]

        for invalid_company_name in invalid_company_names:
            with self.assertRaises(ValidationError):
                validate_company_name_content(company_name=invalid_company_name)

    def test_valid_company_names(self):
        valid_company_names = [
            "Alpha",
            "Beta123",
            "Tech Solutions",
            "Nova Group",
            "Company 24",
            "Digital Space",
            "Future Systems",
            "Global Tech 2026",
            "Prime Holdings",
            "Quantum Labs",
            "Vision 7",
            "Next Level",
            "Smart Business",
            "Rocket Media",
            "Urban Development",
            "Blue Ocean 15",
            "Core Technologies",
            "Modern Retail",
            "Data House",
            "Bright Future 2"
        ]

        for valid_company_name in valid_company_names:
            self.assertEqual(validate_company_name_content(company_name=valid_company_name), None)