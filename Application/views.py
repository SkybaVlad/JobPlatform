from django.http import Http404
from rest_framework import status
from rest_framework.generics import ListCreateAPIView, UpdateAPIView, RetrieveUpdateDestroyAPIView, \
    RetrieveUpdateAPIView, get_object_or_404, ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from django_filters import rest_framework as filters

from Application.filters import VacancyApplicationFilter
from Application.models import Application
from Application.permissions import (CandidateCanNotAccessOtherCandidateApplications,
                                     CandidateCanOnlyCreateApplication, RecruiterIsForbidden, \
                                      WithdrawPermission,
                                     ApplicationModelPermissions, RecruiterCanCheckOnlyApplicationsForOwnCreatedVacancy)
from Application.serializer import VacancyApplicationSerializer, UserApplicationSerializer, \
    WithdrawApplicationSerializer
from Application.utils import get_vacancy_select_related_to_company_or_404
from Resume.permissions import IsSameCandidate
from Vacancy.models import Vacancy

class VacancyApplicationList(ListCreateAPIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [
        IsAuthenticated,
        ApplicationModelPermissions,
        CandidateCanOnlyCreateApplication
    ]
    filter_backends = (filters.DjangoFilterBackend,)
    filterset_class = VacancyApplicationFilter
    serializer_class = VacancyApplicationSerializer

    def get_queryset(self):
        return Application.objects.filter(
            vacancy_id=self.kwargs['vacancy_id']
        )

    def put(self, *args, **kwargs):
        return Response(
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

    def get(self, request, *args, **kwargs):
        vacancy = get_vacancy_select_related_to_company_or_404(
            self.kwargs['vacancy_id']
        )

        if request.user.role == "Recruiter":
            if request.user.id != vacancy.company.recruiter_id:
                return Response(status=status.HTTP_403_FORBIDDEN)

        queryset = self.filter_queryset(
            self.get_queryset()
        )

        serializer = self.get_serializer(
            queryset,
            many=True
        )
        return Response(data=serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        vacancy = get_object_or_404(
            queryset=Vacancy.objects.all(),
            pk=self.kwargs['vacancy_id']
        )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        serializer.save(
            candidate=self.request.user,
            vacancy=vacancy
        )
        return Response(data=serializer.data, status=status.HTTP_201_CREATED)

class AppliedApplicationDetail(RetrieveUpdateAPIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [
        IsAuthenticated,
        ApplicationModelPermissions,
        CandidateCanOnlyCreateApplication,
        RecruiterCanCheckOnlyApplicationsForOwnCreatedVacancy
    ]
    queryset = Application.objects.all()
    serializer_class = VacancyApplicationSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'application_id'

    def get_queryset(self):
        return Application.objects.filter(
            vacancy=self.kwargs['vacancy_id']
        )

    def put(self, *args, **kwargs):
        return Response(
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

class ApplicationWithdraw(UpdateAPIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [
        IsAuthenticated,
        ApplicationModelPermissions,
        WithdrawPermission,
        IsSameCandidate
    ]
    serializer_class = WithdrawApplicationSerializer
    queryset = Application.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'application_id'

    def get_queryset(self):
        return Application.objects.filter(
            vacancy_id=self.kwargs['vacancy_id']
        )

    def put(self, *args, **kwargs):
        return Response(
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

class UserApplicationList(ListAPIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [
        IsAuthenticated,
        ApplicationModelPermissions,
        RecruiterIsForbidden,
        CandidateCanNotAccessOtherCandidateApplications
    ]
    serializer_class = UserApplicationSerializer
    queryset = Application.objects.all()

    def get_queryset(self):
        return Application.objects.filter(
            candidate_id=self.kwargs['user_id']
        )

    def put(self, *args, **kwargs):
        return Response(
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )


class UserApplicationDetail(RetrieveUpdateDestroyAPIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [
        IsAuthenticated,
        ApplicationModelPermissions,
        RecruiterIsForbidden,
        CandidateCanNotAccessOtherCandidateApplications,
    ]
    serializer_class = UserApplicationSerializer
    queryset = Application.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'application_id'

    def get_object(self):
        queryset = self.filter_queryset(self.get_queryset())

        try:
            application = queryset.select_related(
                "vacancy",
                "resume"
            ).get(
                pk=self.kwargs['application_id']
            )
        except Application.DoesNotExist:
            raise Http404

        return application

    def get_queryset(self):
        return Application.objects.filter(
            candidate_id=self.kwargs['user_id']
        )

    def put(self, *args, **kwargs):
        return Response(
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )