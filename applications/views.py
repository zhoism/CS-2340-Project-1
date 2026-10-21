from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from jobs.models import Job
from .clusters import applicant_clusters
from .models import Application
from django.contrib import messages

# Create your views here.
@login_required
def apply(request, job_id):
    ## only active jobs take applications (a removed or closed job 404s even if you type the url)
    job = get_object_or_404(Job, id=job_id, status=Job.Status.ACTIVE)

    if not request.user.is_job_seeker:
        return redirect("jobs:detail", pk=job.id)

    if Application.objects.filter(applicant=request.user, job=job).exists():
            messages.info(request, "You've already applied to this job.")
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
        messages.success(request, "Application submitted.")
        return redirect("jobs:detail", pk=job.id)

    return render(request, "applications/apply.html", {"job": job})


@login_required
def application_detail(request, id):
    application = get_object_or_404(Application, id=id)

    ## the job's recruiter and the applicant themself can see it; anyone else goes to the job page
    if request.user not in (application.job.posted_by, application.applicant):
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

    columns = [
    {"key": key, "label": label,
     "apps": [a for a in applications if a.status == key]}
    for key, label in Application.Status.choices
    ]
    
    return render(
        request,
        "applications/applicants.html",
        {"job": job, "applications": applications, "columns": columns}
    )

@login_required
def my_applications(request):
    applications = Application.objects.filter(applicant=request.user).select_related("job")

    return render(
        request,
        "applications/my_applications.html",
        {"applications": applications}
    )

@login_required
def update_status(request, id):
    application = get_object_or_404(Application, id=id)

    if application.job.posted_by != request.user:
        return redirect("jobs:detail", pk=application.job.id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        
        if new_status in Application.Status.values:
            application.status = new_status
            application.save()
            
    return redirect("applications:applicants", job_id=application.job.id)


# ---------- story 19: applicant clusters ----------

## map of where this recruiter's applicants are, grouped into clusters (see clusters.py)
## recruiters only; anyone else goes back to the home page
@login_required
def applicant_map(request):
    if not request.user.is_recruiter:
        return redirect("home")
    clusters = applicant_clusters(request.user)
    total = sum(c["count"] for c in clusters)
    return render(request, "applications/applicant_map.html", {"clusters": clusters, "total": total})

