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
