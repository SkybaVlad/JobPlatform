from django.urls import path
from .import views
urlpatterns = [
    path("<int:vacancy_id>/applications/<int:application_id>", views.AppliedApplicationDetail.as_view(), name="vacancy-application-detail"),
    path("<int:vacancy_id>/applications/<int:application_id>/withdraw/", views.ApplicationWithdraw.as_view(), name="vacancy-application-withdraw"),
    path("<int:user_id>/applications/<int:application_id>/", views.UserApplicationDetail.as_view(), name="user-application-detail")
]