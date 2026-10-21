from django.urls import path

from . import views

# Namespace: refer to these as "saved_searches:list", "saved_searches:run", etc.
app_name = "saved_searches"

urlpatterns = [
    # /saved-searches/ lists the recruiter's saved searches with their new-match counts
    path("", views.search_list, name="list"),
    # POST-only: save the filters from the Candidates page
    path("save/", views.search_save, name="save"),
    # /saved-searches/5/ the results for one saved search; opening it marks them as seen
    path("<int:pk>/", views.search_run, name="run"),
    # POST-only: delete a saved search
    path("<int:pk>/delete/", views.search_delete, name="delete"),
]
