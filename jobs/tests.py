from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Job

User = get_user_model()

# The minimum fields a valid job form needs.
JOB_DATA = {
    "title": "Backend Intern",
    "company": "Acme",
    "description": "Build APIs.",
    "skills": "Python, Django",
    "location": "Atlanta, GA",
    "remote_type": "hybrid",
    "salary_min": 25,
    "salary_max": 35,
    "salary_period": "hourly",
}


class JobPostingTests(TestCase):
    def setUp(self):
        self.recruiter = User.objects.create_user(
            username="rita", password="pw-rita-123", role=User.Role.RECRUITER
        )

    ## a recruiter can post a job and it's saved as theirs
    def test_recruiter_can_post_job(self):
        self.client.login(username="rita", password="pw-rita-123")
        response = self.client.post(reverse("jobs:create"), JOB_DATA)
        job = Job.objects.get(title="Backend Intern")
        self.assertRedirects(response, reverse("jobs:detail", args=[job.pk]))
        self.assertEqual(job.posted_by, self.recruiter)
        self.assertEqual(job.status, Job.Status.ACTIVE)

    ## a job seeker is sent to login and nothing is saved
    def test_job_seeker_cannot_post_job(self):
        User.objects.create_user(username="sam", password="pw-sam-123")  # default role: job seeker
        self.client.login(username="sam", password="pw-sam-123")
        response = self.client.post(reverse("jobs:create"), JOB_DATA)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)
        self.assertFalse(Job.objects.exists())

    ## a recruiter gets a 404 when editing someone else's job, and the job is unchanged
    def test_recruiter_cannot_edit_another_recruiters_job(self):
        job = Job.objects.create(posted_by=self.recruiter, **JOB_DATA)
        User.objects.create_user(
            username="otto", password="pw-otto-123", role=User.Role.RECRUITER
        )
        self.client.login(username="otto", password="pw-otto-123")
        response = self.client.post(
            reverse("jobs:edit", args=[job.pk]), {**JOB_DATA, "title": "Hijacked"}
        )
        self.assertEqual(response.status_code, 404)
        job.refresh_from_db()
        self.assertEqual(job.title, "Backend Intern")
