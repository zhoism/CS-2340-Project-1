from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from jobs.models import Job
from .models import Application

# Create your views here.
@login_required
def apply(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    if not request.user.is_job_seeker:
        return redirect("jobs:detail", pk=job.id)

    if request.method == "POST":
        resume = request.FILES.get("resume")
        additional_info = request.POST.get("additional_info", "")

        application = Application.objects.create(
            applicant=request.user,
            job=job,
            resume=resume,
            additional_info=additional_info,
        )
        return redirect("jobs:detail", pk=job.id)

    return render(request, "applications/apply.html", {"job": job})


@login_required
def application_detail(request, id):
    application = get_object_or_404(Application, id=id)

    if application.job.posted_by != request.user:
        return redirect("jobs:detail", pk=application.job.id)

    return render(
        request,
        "applications/detail.html",
        {"application": application}
    )

@login_required
def applicants(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    if job.posted_by != request.user:
        return redirect("jobs:detail", pk=job.id)

    applications = job.applications.all()

    return render(
        request,
        "applications/applicants.html",
        {"job": job, "applications": applications}
    )