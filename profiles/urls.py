
from django.urls import path
from . import views
app_name = "profiles"

urlpatterns = [
    # default /profile will lead to user profile view; runs view_profile function in views
    path("", views.view_profile, name="view"),
    # /profile/edit, runs view function edit_profile - 
    path("edit/", views.edit_profile, name="edit"),
    #adding, editing, and deleting education and experience
    path("add-education/", views.add_education, name="add_education"),
    path("add-experience/", views.add_experience, name="add_experience"),
    #deleting and editing views
    path('<int:id>/delete_education/',views.delete_education, name='delete_education'),
    path('<int:id>/delete_experience/',views.delete_experience, name='delete_experience'),
    path('<int:id>/edit_education/',views.edit_education, name='edit_education'),
    path('<int:id>/edit_experience/',views.edit_experience, name='edit_experience'),
    path("settings/", views.settings, name="settings"),
    path("add-project/", views.add_project, name="add_project"),
    path("project/<int:id>/edit/", views.edit_project, name="edit_project"),
    path("project/<int:id>/delete/", views.delete_project, name="delete_project"),
    path("candidates/", views.candidate_search, name="candidate_search"),
    path("candidates/<int:user_id>/email/", views.email_candidate, name="email_candidate"),
    path("candidates/<int:user_id>/", views.candidate_profile, name="candidate_profile"),
]
