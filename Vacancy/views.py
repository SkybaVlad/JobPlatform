from django.http import Http404
from rest_framework.generics import RetrieveUpdateDestroyAPIView, ListCreateAPIView
from rest_framework.permissions import IsAuthenticated, DjangoModelPermissions
from rest_framework_simplejwt.authentication import JWTAuthentication
from django_filters import rest_framework as filters


from Vacancy.models import Vacancy
from Vacancy.permissions import IsSameRecruiter
from Vacancy.serializer import VacancySerializer
from Vacancy.filters import VacanciesFilter

class VacancyList(ListCreateAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated,
                          DjangoModelPermissions,
                          IsSameRecruiter]
    filter_backends = (filters.DjangoFilterBackend,)
    filterset_class = VacanciesFilter
    serializer_class = VacancySerializer
    queryset = Vacancy.objects.all()

    def get_queryset(self):
        queryset = Vacancy.objects.all()

        if self.request.user.role == "Recruiter":
            queryset = queryset.filter(company__recruiter=self.request.user)

        if self.request.user.role == "Candidate":
            allowed_status = "Published"
            queryset = queryset.filter(status=allowed_status)

        return queryset

    def perform_create(self, serializer):
        serializer.save(
            recruiter=self.request.user
        )

class VacancyDetail(RetrieveUpdateDestroyAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated,
                          DjangoModelPermissions,
                          IsSameRecruiter]
    serializer_class = VacancySerializer
    queryset = Vacancy.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'vacancy_id'

    def get_queryset(self):
        queryset = Vacancy.objects.all()

        if self.request.user.role == "Candidate":
            allowed_status = "Published"
            queryset = queryset.filter(status=allowed_status)

        return queryset

    def get_object(self):
        try:
            vacancy = self.get_queryset().select_related(
                "company"
            ).get(
                id=self.kwargs['vacancy_id']
            )
        except Vacancy.DoesNotExist:
            raise Http404
        else:
            self.check_object_permissions(self.request, vacancy)
            return vacancy