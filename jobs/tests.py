from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Job

User = get_user_model()


class JobTests(TestCase):
    def setUp(self):
        self.recruiter = User.objects.create_user(
            username="rita", password="pw-rita-123", role=User.Role.RECRUITER
        )

    ## a recruiter can post a job
    def test_recruiter_can_post_job(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.client.post(reverse("jobs:create"), {
            "title": "Backend Intern",
            "company": "Acme",
            "description": "Build APIs.",
            "location": "Atlanta, GA",
            "remote_type": "on_site",
            "salary_period": "yearly",
        })
        self.assertTrue(Job.objects.filter(title="Backend Intern").exists())

    ## an admin can remove a job
    def test_admin_can_remove_job(self):
        job = Job.objects.create(
            posted_by=self.recruiter, title="Spam", company="Spam",
            description="spam", location="Nowhere",
        )
        User.objects.create_user(username="ada", password="pw-ada-123", role=User.Role.ADMIN)

        self.client.login(username="ada", password="pw-ada-123")
        self.client.post(reverse("jobs:remove", args=[job.pk]))

        job.refresh_from_db()
        self.assertEqual(job.status, Job.Status.REMOVED)
