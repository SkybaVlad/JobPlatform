from django.urls import path
from Company import views
urlpatterns = [
    path("", views.CompanyList.as_view(), name="companies"),
    path("<int:company_id>/", views.CompanyDetail.as_view(), name='company-detail')
]