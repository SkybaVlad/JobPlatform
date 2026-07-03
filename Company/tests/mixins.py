class CreateCompanyUrlsMixin:
    @staticmethod
    def build_api_url_to_companies():
        return '/companies/'

    @staticmethod
    def build_api_url_to_specific_company (company_id):
        return f'/companies/{company_id}/'
