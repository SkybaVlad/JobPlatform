from rest_framework.generics import RetrieveUpdateDestroyAPIView, ListCreateAPIView
from rest_framework.permissions import IsAuthenticated, DjangoModelPermissions

from Company.filters import CompaniesFilter
from Company.models import Company
from Company.permissions import IsRecruitersCompany
from Company.serializer import CompanySerializer
from rest_framework_simplejwt.authentication import JWTAuthentication
from django_filters import rest_framework as filters

class CompanyList(ListCreateAPIView):
    # DjangoModelPermissions will check that candidate has
    # view_company perm and recruiter has view_company and add_company perm
    authentication_classes = [JWTAuthentication]
    permission_classes = [
        IsAuthenticated,
        DjangoModelPermissions
    ]
    serializer_class = CompanySerializer
    queryset = Company.objects.all()
    filter_backends = (filters.DjangoFilterBackend,)
    filterset_class = CompaniesFilter

    # we pass user here because serializer doesn't have recruiter field
    # because it can be extracted from request to prevent situations
    # when recruiter can create company provided another recruiter id
    def perform_create(self, serializer):
        serializer.save(recruiter=self.request.user)

class CompanyDetail(RetrieveUpdateDestroyAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [
        IsAuthenticated,
        DjangoModelPermissions,
        IsRecruitersCompany
    ]
    serializer_class = CompanySerializer
    queryset = Company.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'company_id'
