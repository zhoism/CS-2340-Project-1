from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView
from jobs.models import Job
from profiles.models import JobSeekerProfile

from .forms import SignUpForm
from .models import User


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
                jobs = Job.objects.filter( posted_by=self.request.user, status=Job.Status.ACTIVE)
                candidates = JobSeekerProfile.objects.filter(
                    user__role=User.Role.JOB_SEEKER, user__is_active=True, show_skills=True
                ).select_related("user")

                recommendations = []
                
                for candidate in candidates:
                    candidate_skills = {skill.casefold() for skill in candidate.skill_list()}
                    matching_jobs = []
                    best_score = 0

                    for job in jobs:
                        job_skills = {skill.casefold() for skill in job.skill_list}
                        matching_skills = candidate_skills & job_skills

                        if matching_skills:
                            matching_jobs.append(job)
                            score = len(matching_skills) / len(job_skills)
                            best_score = max(best_score, score)
                    if matching_jobs:
                        recommendations.append({
                            "profile": candidate,
                            "matching_jobs": matching_jobs,
                            "score": best_score,
                        })
                recommendations.sort(key=lambda rec: rec["score"], reverse=True)
                context["candidate_recommendations"] = recommendations[:3]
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


# ---------- story 21: admins manage users and roles ----------

## same rule as job moderation: the Administrator role, or a superuser
def is_platform_admin(user):
    if not user.is_authenticated:
        return False
    if user.is_admin_role:
        return True
    if user.is_superuser:
        return True
    return False


def admin_required(view):
    return login_required(user_passes_test(is_platform_admin)(view))


## lists every user. ?role=recruiter (or job_seeker, admin) in the url shows only that role
@admin_required
def manage_users(request):
    users = User.objects.order_by("username")

    role = request.GET.get("role")
    if role in User.Role.values:
        users = users.filter(role=role)

    context = {
        "users": users,
        "role": role,
        "roles": User.Role.choices,  ## for the filter links and the role dropdowns
    }
    return render(request, "accounts/manage_users.html", context)


## saves one user's role and active status from their form on the users page
@admin_required
@require_POST
def update_user(request, pk):
    account = get_object_or_404(User, pk=pk)

    ## admins can't change their own account, so they can't lock themselves out
    if account == request.user:
        messages.error(request, "You can't change your own account.")
        return redirect("manage_users")

    role = request.POST.get("role")
    if role in User.Role.values:
        account.role = role

    ## an unchecked checkbox isn't sent at all, so missing means deactivated (can't log in)
    account.is_active = "is_active" in request.POST
    account.save()

    messages.success(request, f"Updated {account.username}.")
    return redirect("manage_users")
