import django_filters
from Company.models import Company

class CompaniesFilter(django_filters.FilterSet):
    company_name = django_filters.CharFilter(field_name='company_name', lookup_expr='icontains')

    class Meta:
        model = Company
        fields = ['company_name']
