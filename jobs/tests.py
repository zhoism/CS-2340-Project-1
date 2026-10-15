from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .geo import distance_miles, jobs_within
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

    ## a user can filter for jobs
    def test_job_search_filters_correctly(self):
        ## job seekers search, recruiters get sent to their own listings
        User.objects.create_user(username="sid", password="pw-sid-123")
        self.client.login(username="sid", password="pw-sid-123")
        
        # Create test jobs
        job1 = Job.objects.create(
            posted_by=self.recruiter,
            title="Software Engineer",
            company="Tech Corp",
            description="Django developer needed",
            skills="Python, Django, SQL",
            location="Atlanta, GA",
            salary_max=100000,
            remote_type="remote",
            visa_sponsorship=True
        )
        job2 = Job.objects.create(
            posted_by=self.recruiter,
            title="Frontend Developer",
            company="Design Co",
            description="React expert",
            skills="JavaScript, React, CSS",
            location="New York, NY",
            salary_max=70000,
            remote_type="on_site",
            visa_sponsorship=False
        )    
        # Test filtering by title/skill
        response = self.client.get(reverse("jobs:search"), {"title": "Software"})
        self.assertIn(job1, response.context["jobs"])
        self.assertNotIn(job2, response.context["jobs"])

        # Test filtering by minimum salary
        response = self.client.get(reverse("jobs:search"), {"salary_min": 85000})
        self.assertIn(job1, response.context["jobs"])
        self.assertNotIn(job2, response.context["jobs"])

        # Test filtering by visa sponsorship
        response = self.client.get(reverse("jobs:search"), {"visa_sponsorship": "true"})
        self.assertIn(job1, response.context["jobs"])
        self.assertNotIn(job2, response.context["jobs"])


class DistanceTests(TestCase):
    ## same point is 0 miles apart
    def test_same_point_is_zero(self):
        self.assertEqual(distance_miles(33.77, -84.39, 33.77, -84.39), 0)

    ## one degree of latitude is about 69 miles
    def test_one_degree_latitude(self):
        self.assertAlmostEqual(distance_miles(0, 0, 1, 0), 69.1, delta=0.5)

    ## A to B is the same as B to A
    def test_symmetric(self):
        self.assertAlmostEqual(
            distance_miles(33.77, -84.39, 34.05, -118.24),
            distance_miles(34.05, -118.24, 33.77, -84.39),
        )

    ## only pinned jobs inside the radius come back
    def test_jobs_within(self):
        recruiter = User.objects.create_user(
            username="rita", password="pw-rita-123", role=User.Role.RECRUITER
        )

        def make_job(title, lat, lng):
            return Job.objects.create(
                posted_by=recruiter, title=title, company="Acme",
                description="x", location="x", latitude=lat, longitude=lng,
            )

        near = make_job("Near", 33.78, -84.39)     # about 1 mile away
        make_job("Far", 34.05, -118.24)            # Los Angeles
        make_job("No pin", None, None)

        result = jobs_within(Job.objects.all(), 33.77, -84.39, 10)
        self.assertEqual(result, [near])
