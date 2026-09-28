from django.contrib.auth import login
from django.shortcuts import redirect, render
from django.views.generic import TemplateView
from jobs.models import Job
from profiles.models import JobSeekerProfile

from .forms import SignUpForm


class HomeView(TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if self.request.user.is_authenticated:
            if self.request.user.is_job_seeker:
                context["recommended_jobs"] = Job.objects.filter(
                    status=Job.Status.ACTIVE
                )[:3]

            elif self.request.user.is_recruiter:
                context["recommended_candidates"] = JobSeekerProfile.objects.filter(
                    user__role="job_seeker"
                ).select_related("user").prefetch_related("education_entries")[:2]

        return context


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