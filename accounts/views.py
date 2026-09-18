from django.contrib.auth import login
from django.shortcuts import redirect, render
from django.views.generic import TemplateView

from .forms import SignUpForm


class HomeView(TemplateView):
    template_name = "home.html"


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = SignUpForm()
    return render(request, "accounts/signup.html", {"form": form})

## simple form. POST, validate, then save the user, and then login so they are logged in immediately, and redirect home.
## If failed, re-redner with errors