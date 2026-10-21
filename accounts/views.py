import csv

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView
from applications.models import Application
from jobs.models import Job
from profiles.models import JobSeekerProfile
from saved_searches.views import new_matches

from .forms import SignUpForm
from .models import User
from reports.models import Report


class HomeView(TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if self.request.user.is_authenticated:
            if self.request.user.is_job_seeker:
                ## active jobs the seeker hasn't applied to yet
                jobs = Job.objects.filter(status=Job.Status.ACTIVE).exclude(
                    applications__applicant=self.request.user
                )
                profile = JobSeekerProfile.objects.filter(user=self.request.user).first()

                seeker_skills = set()
                if profile:
                    seeker_skills = {skill.casefold() for skill in profile.skill_list()}

                ## score each job by the share of its skills the seeker has
                recommendations = []
                for job in jobs:
                    job_skills = {skill.casefold() for skill in job.skill_list}
                    matching_skills = seeker_skills & job_skills

                    if matching_skills:
                        recommendations.append((len(matching_skills) / len(job_skills), job))

                recommendations.sort(key=lambda rec: rec[0], reverse=True)

                if recommendations:
                    context["recommended_jobs"] = [job for score, job in recommendations[:3]]
                else:
                    ## no skills on the profile, or nothing matches: show the newest jobs instead
                    context["recommended_jobs"] = jobs[:3]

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

                
                ## story 16: saved searches that have candidates the recruiter hasn't been shown yet
                alerts = []
                for search in self.request.user.saved_searches.all():
                    new_count = new_matches(search).count()
                    if new_count:
                        alerts.append({"search": search, "new_count": new_count})
                context["saved_search_alerts"] = alerts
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

    was_active = account.is_active

    role = request.POST.get("role")
    if role in User.Role.values:
        account.role = role

    ## an unchecked checkbox isn't sent at all, so missing means deactivated (can't log in)
    if request.POST.get("action") == "deactivate":
        account.is_active = False
    else:
        account.is_active = "is_active" in request.POST

    account.save()
    if was_active and not account.is_active:
        closed = Report.close_review_reports(user=account, status=Report.Status.ACTION_TAKEN)
        if closed:
            messages.info(request, str(closed) + " open report(s) on " + str(account.username) + " marked Action Taken.")
    
    messages.success(request, f"Updated {account.username}.")


    report_id = request.POST.get("report_id")
    if report_id:
        return redirect("reports:detail", id=report_id)
    return redirect("manage_users")


# ---------- story 23: admins export data as CSV ----------

## the export page: one download button per table, with how many rows each has
@admin_required
def export_data(request):
    context = {
        "counts": {
            "users": User.objects.count(),
            "jobs": Job.objects.count(),
            "applications": Application.objects.count(),
        }
    }
    return render(request, "accounts/export.html", context)


## downloads one table as a .csv file that opens in Excel / Google Sheets
## kind is "users", "jobs", or "applications" from the url; anything else is a 404
## no passwords or private profile details, just what's needed to analyze usage
@admin_required
def export_csv(request, kind):
    if kind == "users":
        header = ["id", "username", "email", "role", "active", "date_joined"]
        rows = [
            [u.id, u.username, u.email, u.get_role_display(), u.is_active, u.date_joined.date()]
            for u in User.objects.order_by("id")
        ]
    elif kind == "jobs":
        header = ["id", "title", "company", "location", "type", "status", "posted_by", "created", "applications"]
        rows = [
            [j.id, j.title, j.company, j.location, j.get_remote_type_display(), j.get_status_display(),
             j.posted_by.username, j.created_at.date(), j.num_applications]
            for j in Job.objects.select_related("posted_by")
                    .annotate(num_applications=Count("applications")).order_by("id")
        ]
    elif kind == "applications":
        header = ["id", "job", "company", "applicant", "status", "applied"]
        rows = [
            [a.id, a.job.title, a.job.company, a.applicant.username, a.get_status_display(), a.created_at.date()]
            for a in Application.objects.select_related("job", "applicant").order_by("id")
        ]
    else:
        raise Http404

    ## Content-Disposition makes the browser download it as a file, named with today's date
    response = HttpResponse(content_type="text/csv")
    filename = f"{kind}-{timezone.now():%Y-%m-%d}.csv"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    writer = csv.writer(response)
    writer.writerow(header)
    writer.writerows(rows)
    return response

