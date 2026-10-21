from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from profiles.models import JobSeekerProfile

from .models import SavedSearch

User = get_user_model()


class SavedSearchTests(TestCase):
    def setUp(self):
        self.recruiter = User.objects.create_user(
            username="rita", password="pw-rita-123", role=User.Role.RECRUITER
        )
        self.seeker = User.objects.create_user(username="sid", password="pw-sid-123")
        self.profile = JobSeekerProfile.objects.create(user=self.seeker, skills="Python, SQL")

    ## helper: save a search the way the Save button on the Candidates page does
    def save_search(self, name="Python people", query="skills=python"):
        return self.client.post(reverse("saved_searches:save"), {"name": name, "query": query})

    ## helper: add another job seeker with the given skills
    def add_candidate(self, username, skills, **profile_fields):
        user = User.objects.create_user(username=username, password="pw-" + username + "-123")
        return JobSeekerProfile.objects.create(user=user, skills=skills, **profile_fields)

    ## a recruiter can save a search, and the people who match right now start out as seen
    def test_recruiter_can_save_search(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.save_search()

        search = SavedSearch.objects.get()
        self.assertEqual(search.recruiter, self.recruiter)
        self.assertEqual(search.query, "skills=python")
        self.assertIn(self.profile, search.seen_candidates.all())

    ## a search with no filters can't be saved
    def test_search_without_filters_is_rejected(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.save_search(query="skills=&location=&projects=")

        self.assertEqual(SavedSearch.objects.count(), 0)

    ## a search needs a name
    def test_search_without_name_is_rejected(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.save_search(name="")

        self.assertEqual(SavedSearch.objects.count(), 0)

    ## job seekers can't save searches
    def test_job_seeker_cannot_save_search(self):
        self.client.login(username="sid", password="pw-sid-123")
        self.save_search()

        self.assertEqual(SavedSearch.objects.count(), 0)

    ## right after saving there is nothing new, then a candidate who matches later counts as new
    def test_new_candidate_is_counted(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.save_search()

        response = self.client.get(reverse("saved_searches:list"))
        self.assertEqual(response.context["rows"][0]["new_count"], 0)

        self.add_candidate("sam", "Python, Django")
        response = self.client.get(reverse("saved_searches:list"))
        self.assertEqual(response.context["rows"][0]["new_count"], 1)

    ## candidates who don't match the filters, or hide that field, or are deactivated, aren't new
    def test_only_real_matches_are_new(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.save_search()

        self.add_candidate("sue", "Java, Kotlin")
        self.add_candidate("sol", "Python", show_skills=False)
        gone = self.add_candidate("gus", "Python")
        gone.user.is_active = False
        gone.user.save()

        response = self.client.get(reverse("saved_searches:list"))
        self.assertEqual(response.context["rows"][0]["new_count"], 0)

    ## opening a saved search tags the new candidates, then marks them as seen
    def test_running_search_marks_new_candidates_seen(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.save_search()
        sam = self.add_candidate("sam", "Python, Django")
        search = SavedSearch.objects.get()

        response = self.client.get(reverse("saved_searches:run", args=[search.pk]))
        self.assertEqual(response.context["new_ids"], {sam.pk})
        self.assertEqual(response.context["candidates"][0], sam)   ## new ones are listed first
        self.assertEqual(len(response.context["candidates"]), 2)

        response = self.client.get(reverse("saved_searches:run", args=[search.pk]))
        self.assertEqual(response.context["new_ids"], set())

    ## the home page tells a recruiter which saved searches have new candidates
    def test_home_page_shows_new_match_alert(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.save_search()
        self.add_candidate("sam", "Python, Django")

        response = self.client.get(reverse("home"))
        alerts = response.context["saved_search_alerts"]
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["new_count"], 1)

    ## a recruiter can delete their own saved search
    def test_recruiter_can_delete_search(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.save_search()
        search = SavedSearch.objects.get()

        self.client.post(reverse("saved_searches:delete", args=[search.pk]))
        self.assertEqual(SavedSearch.objects.count(), 0)

    ## another recruiter can't open or delete someone else's saved search
    def test_other_recruiter_cannot_touch_search(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.save_search()
        search = SavedSearch.objects.get()
        self.client.logout()

        User.objects.create_user(username="rob", password="pw-rob-123", role=User.Role.RECRUITER)
        self.client.login(username="rob", password="pw-rob-123")

        response = self.client.get(reverse("saved_searches:run", args=[search.pk]))
        self.assertEqual(response.status_code, 404)
        response = self.client.post(reverse("saved_searches:delete", args=[search.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertEqual(SavedSearch.objects.count(), 1)
