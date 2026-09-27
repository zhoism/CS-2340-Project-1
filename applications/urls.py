from django.urls import path
from . import views

app_name = "applications"

urlpatterns = [
    path("job/<int:job_id>/apply/", views.apply, name="apply"),
    path("<int:id>/", views.application_detail, name="detail"),
    path("job/<int:job_id>/applicants/", views.applicants, name="applicants"),
]