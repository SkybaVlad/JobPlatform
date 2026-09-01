from django.urls import path
from . import views
urlpatterns = [
    path("", views.ResumesListView.as_view(), name="resumes"),
    path("<int:resume_id>/", views.ResumeDetailView.as_view(), name="resume-detail"),
]