from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from jobs.models import Job
from profiles.models import JobSeekerProfile

from .clusters import applicant_clusters, applicant_pins
from .models import Application

User = get_user_model()


class ApplicantMapTests(TestCase):
    def setUp(self):
        self.recruiter = User.objects.create_user(
            username="rita", password="pw-rita-123", role=User.Role.RECRUITER
        )
        self.job = self.make_job(self.recruiter)

    ## remote job, so saving it doesn't try to geocode over the internet
    def make_job(self, recruiter):
        return Job.objects.create(
            posted_by=recruiter, title="Intern", company="Acme",
            description="x", location="Anywhere", remote_type=Job.RemoteType.REMOTE,
        )

    ## a seeker who already has a pin (so no geocoding) and applied to `job`
    def make_applicant(self, username, job, lat=33.77, lng=-84.39, show_location=True):
        seeker = User.objects.create_user(username=username, password="pw-123-abc")
        JobSeekerProfile.objects.create(
            user=seeker, location="Atlanta, GA", latitude=lat, longitude=lng, show_location=show_location
        )
        Application.objects.create(applicant=seeker, job=job)
        return seeker

    ## only my applicants who share their location end up on my map:
    ## a hidden location and another recruiter's applicant are both left out
    def test_pins_respect_privacy_and_ownership(self):
        self.make_applicant("sam", self.job)
        self.make_applicant("hidden", self.job, show_location=False)
        other = User.objects.create_user(username="otto", password="pw-otto-123", role=User.Role.RECRUITER)
        self.make_applicant("theirs", self.make_job(other))

        self.assertEqual(applicant_pins(self.recruiter), [{"latitude": 33.77, "longitude": -84.39, "location": "Atlanta, GA"}])

    ## two applicants around Atlanta make one cluster of 2 (listed first); one in LA is its own cluster
    def test_nearby_applicants_cluster(self):
        self.make_applicant("a1", self.job, 33.77, -84.39)
        self.make_applicant("a2", self.job, 33.95, -84.55)   ## Marietta, ~15 miles away
        self.make_applicant("la", self.job, 34.05, -118.24)

        counts = [c["count"] for c in applicant_clusters(self.recruiter)]
        self.assertEqual(counts, [2, 1])

    ## the map page is for recruiters; a job seeker gets sent home
    def test_map_is_recruiter_only(self):
        User.objects.create_user(username="sid", password="pw-sid-123")
        self.client.login(username="sid", password="pw-sid-123")
        self.assertRedirects(self.client.get(reverse("applications:map")), reverse("home"))

    ## a removed job can't be applied to, even by typing the apply url
    def test_cannot_apply_to_removed_job(self):
        self.job.status = Job.Status.REMOVED
        self.job.save()
        User.objects.create_user(username="sid", password="pw-sid-123")
        self.client.login(username="sid", password="pw-sid-123")

        response = self.client.post(reverse("applications:apply", args=[self.job.id]))
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Application.objects.exists())

    ## a seeker can open their own application (without the recruiter's email button),
    ## but another seeker is sent to the job page instead
    def test_applicant_sees_own_application_only(self):
        ava = self.make_applicant("ava", self.job)
        application = Application.objects.get(applicant=ava)
        url = reverse("applications:detail", args=[application.id])

        self.client.login(username="ava", password="pw-123-abc")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Email Candidate")

        User.objects.create_user(username="bo", password="pw-bo-123")
        self.client.login(username="bo", password="pw-bo-123")
        self.assertRedirects(self.client.get(url), reverse("jobs:detail", args=[self.job.id]))

        self.client.login(username="rita", password="pw-rita-123")
        self.assertContains(self.client.get(url), "Email Candidate")

    ## people who typed the same city get the exact same geocoded point; each still counts,
    ## and someone who applied to two of my jobs counts once
    def test_same_city_applicants_all_count(self):
        self.make_applicant("c1", self.job)
        self.make_applicant("c2", self.job)
        c3 = self.make_applicant("c3", self.job)
        Application.objects.create(applicant=c3, job=self.make_job(self.recruiter))

        self.assertEqual(len(applicant_pins(self.recruiter)), 3)
        self.assertEqual([c["count"] for c in applicant_clusters(self.recruiter)], [3])
