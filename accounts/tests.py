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
