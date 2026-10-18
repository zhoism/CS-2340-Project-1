from django.urls import path
from . import views

app_name = "applications"

urlpatterns = [
    path("job/<int:job_id>/apply/", views.apply, name="apply"),
    path("<int:id>/", views.application_detail, name="detail"),
    path("job/<int:job_id>/applicants/", views.applicants, name="applicants"),
    path("my_applications/", views.my_applications, name="my_applications"),
    path("<int:id>/update_status/", views.update_status, name="update_status"),
    path("map/", views.applicant_map, name="map"),  # story 19
]