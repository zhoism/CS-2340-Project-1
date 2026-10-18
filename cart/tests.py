from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from jobs.models import Job

from .models import SavedJob

User = get_user_model()


class CartTests(TestCase):
    def setUp(self):
        self.recruiter = User.objects.create_user(
            username="rita", password="pw-rita-123", role=User.Role.RECRUITER
        )
        User.objects.create_user(username="sam", password="pw-sam-123")
        ## remote job, so saving it doesn't try to geocode the location over the internet
        self.job = Job.objects.create(
            posted_by=self.recruiter, title="Backend Intern", company="Acme",
            description="x", location="Anywhere", remote_type=Job.RemoteType.REMOTE,
        )

    ## a seeker adds a job and it shows up on their cart page
    ## clicking Add twice still saves it once
    def test_seeker_adds_job(self):
        self.client.login(username="sam", password="pw-sam-123")
        self.client.post(reverse("cart:add", args=[self.job.pk]))
        self.client.post(reverse("cart:add", args=[self.job.pk]))

        self.assertEqual(SavedJob.objects.count(), 1)
        self.assertContains(self.client.get(reverse("cart:index")), "Backend Intern")

    ## Remove takes the job back out of the cart
    def test_seeker_removes_job(self):
        self.client.login(username="sam", password="pw-sam-123")
        self.client.post(reverse("cart:add", args=[self.job.pk]))
        self.client.post(reverse("cart:remove", args=[self.job.pk]))

        self.assertFalse(SavedJob.objects.exists())

    ## recruiters don't get a cart, so their add does nothing
    def test_recruiter_cannot_add(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.client.post(reverse("cart:add", args=[self.job.pk]))

        self.assertFalse(SavedJob.objects.exists())
