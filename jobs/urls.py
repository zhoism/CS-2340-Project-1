from django.urls import path

from . import views

# Namespace: refer to these as "jobs:mine", "jobs:detail", etc.
app_name = "jobs"

urlpatterns = [
    # /jobs/mine/ is the logged-in recruiter's own postings
    path("mine/", views.my_jobs, name="mine"),
    # /jobs/new/ is for posting a new job
    path("new/", views.job_create, name="create"),
    # /jobs/5/ view a job, with the id
    path("<int:pk>/", views.job_detail, name="detail"),
    # /jobs/5/edit/ edit job, if you've posted, by id
    path("<int:pk>/edit/", views.job_edit, name="edit"),
    # /jobs/moderate/ lists every job for administrators (story 22)
    path("moderate/", views.moderate_jobs, name="moderate"),
    # POST-only: hide or un-hide a job
    path("<int:pk>/remove/", views.job_remove, name="remove"),
    path("<int:pk>/restore/", views.job_restore, name="restore"),
    # /jobs/search/: search and filter for jobs
    path("search/", views.job_search, name="search"),
]
