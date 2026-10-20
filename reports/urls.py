from django.urls import path
from . import views

app_name = "reports"
urlpatterns = [
    path("", views.reports_list, name="list"),
    path("<int:id>/", views.report_detail, name="detail"),
    path("<int:id>/update-status", views.report_update_status, name="update_status"),
    path("job/<int:job_id>/", views.report_job, name="report_job"),
    path("user/<int:user_id>/", views.report_user, name="report_user")
]