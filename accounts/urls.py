from django.urls import path

from . import views

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("users/", views.manage_users, name="manage_users"),  # story 21
    path("users/<int:pk>/update/", views.update_user, name="update_user"),
]
## signup, plus the story 21 users page for admins