from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()



## basic test
class PageTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
    

    def test_login_page_loads(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)


    ## tests if a signup worked
    def test_signup_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "carol",
                "email": "carol@example.com",
                "role": "recruiter",
                "password1": "a-strong-pass-987",
                "password2": "a-strong-pass-987",
            },
        )
        self.assertRedirects(response, reverse("home"))
        user = User.objects.get(username="carol")
        self.assertEqual(user.role, User.Role.RECRUITER)
        self.assertTrue(response.wsgi_request.user.is_authenticated)


    ## tests if the signup form refuses an admin signup
    def test_signup_form_does_not_offer_admin_role(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "mallory",
                "email": "m@example.com",
                "role": "admin",
                "password1": "a-strong-pass-987",
                "password2": "a-strong-pass-987",
            },
        )
        self.assertEqual(response.status_code, 200)  # re-rendered with errors
        self.assertFalse(User.objects.filter(username="mallory").exists())

    ## passwords that don't match: the page says why and keeps the username they typed
    def test_signup_shows_field_error(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "bob",
                "role": "recruiter",
                "password1": "a-strong-pass-987",
                "password2": "a-different-pass-987",
            },
        )
        self.assertContains(response, "didn’t match")
        self.assertContains(response, 'value="bob"')


## story 21: an admin changes a seeker into a recruiter from the users page
class ManageUsersTests(TestCase):
    def test_admin_can_change_role(self):
        admin = User.objects.create_user("boss", password="a-strong-pass-987", role=User.Role.ADMIN)
        seeker = User.objects.create_user("sam", password="a-strong-pass-987")
        self.client.force_login(admin)

        self.client.post(reverse("update_user", args=[seeker.pk]), {"role": "recruiter", "is_active": "on"})

        seeker.refresh_from_db()
        self.assertEqual(seeker.role, User.Role.RECRUITER)


## story 23: CSV export
class ExportTests(TestCase):
    def setUp(self):
        User.objects.create_user(username="ada", password="pw-ada-123", role=User.Role.ADMIN)
        User.objects.create_user(username="sam", password="pw-sam-123")

    ## an admin downloads users.csv: it's a file, with a header row and every user in it
    def test_admin_downloads_users_csv(self):
        self.client.login(username="ada", password="pw-ada-123")
        response = self.client.get(reverse("export_csv", args=["users"]))

        self.assertEqual(response["Content-Type"], "text/csv")
        lines = response.content.decode().splitlines()
        self.assertEqual(lines[0], "id,username,email,role,active,date_joined")
        self.assertEqual(len(lines), 3)  # header + ada + sam

    ## a job seeker can't download anything
    def test_seeker_blocked(self):
        self.client.login(username="sam", password="pw-sam-123")
        response = self.client.get(reverse("export_csv", args=["users"]))
        self.assertEqual(response.status_code, 302)  # sent to login
