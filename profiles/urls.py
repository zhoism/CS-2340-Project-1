
from django.urls import path
from . import views

app_name = "profiles"

urlpatterns = [
    #parameters: the URL text, the view function that runs, and a name you can refer to instead of the URL.
    # default /profile will lead to user profile view; runs view_profile function in views
    path("", views.view_profile, name="view"),
    # /profile/edit, runs view function edit_profile - 
    path("edit/", views.edit_profile, name="edit"),
]