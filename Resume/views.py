from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import MethodNotAllowed

from Resume.models import Resume
from Resume.permissions import IsSameCandidate, ResumeDjangoModelPermissions
from Resume.serializer import ResumeSerializer


class ResumesListView(ListCreateAPIView):
    serializer_class = ResumeSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, ResumeDjangoModelPermissions]

    def get_queryset(self):
        queryset = Resume.objects.all()
        # candidate can check only own resumes
        return queryset.filter(candidate=self.request.user)

    def perform_create(self, serializer):
        serializer.save(candidate=self.request.user)

class ResumeDetailView(RetrieveUpdateDestroyAPIView):
    serializer_class = ResumeSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, ResumeDjangoModelPermissions, IsSameCandidate]
    queryset = Resume.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'resume_id'

    def put(self, request, *args, **kwargs):
        raise MethodNotAllowed(method=request.method)