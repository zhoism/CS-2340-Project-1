from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.views.decorators.http import require_POST, require_http_methods
from .models import Report
from .forms import ReportForm
from jobs.models import Job
from accounts.models import User

# Create your views here.
def is_moderator(user):
    if not user.is_authenticated:
        return False
    if user.is_admin_role:
        return True
    if user.is_superuser:
        return True
    return False

def moderator_required(view):
    return login_required(user_passes_test(is_moderator)(view))

@moderator_required
def reports_list(request):
    reports = Report.objects.select_related("reporter", "reported_job", "reported_user").all()
    status = request.GET.get("status")
    if (status in Report.Status.values):
        reports = reports.filter(status=status)

    context = {
        "reports": reports,
        "status": status,
        "statuses": Report.Status.choices,
    }

    return render(request, "reports/reports_list.html", context)

@moderator_required
@require_POST
def report_update_status(request, id):
    report = get_object_or_404(Report, id=id)
    new_status = request.POST.get("status")

    if new_status not in [
        Report.Status.DISMISSED,
        Report.Status.ACTION_TAKEN,
    ]:
        messages.error(request, "Invalid report status.")
        return redirect("reports:detail", id=report.id)

    num = Report.close_review_reports(
        status=new_status,
        job=report.reported_job,
        user=report.reported_user,
    )
    label = Report.Status(new_status).label
    if num > 1:
        messages.success(request, str(num) + " reports on this content marked " + str(label) + ".")
    else:
        messages.success(request, "Report #" + str(report.id) + " marked " + str(label) + ".")

    return redirect("reports:detail", id=report.id)

def _already_reported(reporter, *, job=None, user=None):
    """True if this person already has an open report on the same target."""
    return (Report.objects.filter(reporter=reporter, reported_job=job, reported_user=user).exists())

@login_required
@require_http_methods(["GET", "POST"])
def report_job(request, job_id):
    job = get_object_or_404(Job, pk=job_id)

    if job.posted_by_id == request.user.id:
        messages.error(request, "You can't report your own job posting.")
        return redirect("jobs:detail", pk=job.pk)
    if _already_reported(request.user, job=job):
        messages.info(request, "You've already reported this job.")
        return redirect("jobs:detail", pk=job.pk)

    if request.method == "POST":
        report = Report(reporter=request.user, reported_job=job, reported_user=None)
        form = ReportForm(request.POST, instance=report)
        if form.is_valid():
            form.save()
            messages.success(request, "Your report has been submitted.")
            return redirect("jobs:detail", pk=job.pk)
    else:
        form = ReportForm()
    return render(request, "reports/report_form.html", {
        "form": form,
        "target": job,
        "target_type": "job",
    })

@login_required
@require_http_methods(["GET", "POST"])
def report_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user == request.user:
        messages.error(request, "You cannot report your own account.")
        return redirect("profiles:view", user.id)
    if _already_reported(request.user, user=user):
        messages.info(request, "You've already reported this user.")
        return redirect("profiles:candidate_profile", user.id)

    if request.method == "POST":
        report = Report(reporter=request.user, reported_job=None, reported_user=user)
        form = ReportForm(request.POST, instance=report)
        if form.is_valid():
            form.save()
            messages.success(request, "Your report has been submitted.")
            return redirect("profiles:candidate_profile", user.id)
    else:
        form = ReportForm()
    return render(request, "reports/report_form.html", {
        "form": form,
        "target": user,
        "target_type": "user",
    })

@moderator_required
def report_detail(request, id):
    report = get_object_or_404(Report.objects.select_related("reporter", "reported_job", "reported_user"), id=id)
    is_open = report.status not in [Report.Status.DISMISSED, Report.Status.ACTION_TAKEN]
    return render(request, "reports/report_detail.html", {"report": report, "is_open": is_open})

