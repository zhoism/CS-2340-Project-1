from django.contrib.auth import get_user_model
from django.test import TestCase

from jobs.models import Job
from profiles.models import JobSeekerProfile

from .clusters import applicant_pins
from .models import Application

User = get_user_model()


class ApplicantPinTests(TestCase):
    def setUp(self):
        self.recruiter = User.objects.create_user(
            username="rita", password="pw-rita-123", role=User.Role.RECRUITER
        )
        self.job = self.make_job(self.recruiter)

    def make_job(self, recruiter):
        return Job.objects.create(
            posted_by=recruiter, title="Intern", company="Acme",
            description="x", location="Atlanta, GA",
        )

    ## a seeker with a profile pin who applied to `job`
    def make_applicant(self, username, job, lat=33.77, lng=-84.39, show_location=True):
        seeker = User.objects.create_user(username=username, password="pw-123-abc")
        JobSeekerProfile.objects.create(
            user=seeker, latitude=lat, longitude=lng, show_location=show_location
        )
        Application.objects.create(applicant=seeker, job=job)
        return seeker

    ## a pinned applicant shows up
    def test_pinned_applicant_included(self):
        self.make_applicant("sam", self.job)
        self.assertEqual(applicant_pins(self.recruiter), [{"latitude": 33.77, "longitude": -84.39}])

    ## privacy: show_location off means no pin
    def test_hidden_location_excluded(self):
        self.make_applicant("sam", self.job, show_location=False)
        self.assertEqual(applicant_pins(self.recruiter), [])

    ## no pin set means nothing to show
    def test_unpinned_applicant_excluded(self):
        self.make_applicant("sam", self.job, lat=None, lng=None)
        self.assertEqual(applicant_pins(self.recruiter), [])

    ## applicants to another recruiter's job are not shown
    def test_other_recruiters_applicants_excluded(self):
        other = User.objects.create_user(
            username="otto", password="pw-otto-123", role=User.Role.RECRUITER
        )
        self.make_applicant("sam", self.make_job(other))
        self.assertEqual(applicant_pins(self.recruiter), [])

    ## applying to two of the same recruiter's jobs still counts once
    def test_applicant_counted_once(self):
        seeker = self.make_applicant("sam", self.job)
        Application.objects.create(applicant=seeker, job=self.make_job(self.recruiter))
        self.assertEqual(len(applicant_pins(self.recruiter)), 1)
