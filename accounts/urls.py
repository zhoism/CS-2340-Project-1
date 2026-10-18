from django.urls import path

from . import views

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("users/", views.manage_users, name="manage_users"),  # story 21
    path("users/<int:pk>/update/", views.update_user, name="update_user"),
    path("export/", views.export_data, name="export_data"),  # story 23
    path("export/<str:kind>.csv", views.export_csv, name="export_csv"),
]
## signup, plus the story 21 users page for admins