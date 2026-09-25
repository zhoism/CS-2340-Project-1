from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render

from .forms import JobForm
from .models import Job


def recruiter_required(view):
    """Only logged-in recruiters can see this; everyone else redirected to login."""
    return login_required(user_passes_test(lambda u: u.is_recruiter)(view))


@recruiter_required
def my_jobs(request):  # returns all of a recruiter's jobs
    jobs = request.user.jobs.all()
    return render(request, "jobs/my_jobs.html", {"jobs": jobs})


@recruiter_required
def job_create(request): ##Calls JobForm to create a job with the fields
    form = JobForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        job = form.save(commit=False)
        job.posted_by = request.user
        job.save()
        messages.success(request, "Job posted.")
        return redirect("jobs:detail", pk=job.pk)
    return render(request, "jobs/job_form.html", {"form": form, "is_edit": False})


@recruiter_required
def job_edit(request, pk): 
    job = get_object_or_404(Job, pk=pk, posted_by=request.user) # pull form only if you posted it
    form = JobForm(request.POST or None, instance=job) ## build jobform from existing job
    if request.method == "POST" and form.is_valid():  ## if saved and valid form
        form.save()
        messages.success(request, "Job updated.")
        return redirect("jobs:detail", pk=job.pk) #redirect to job page
    return render(request, "jobs/job_form.html", {"form": form, "is_edit": True, "job": job}) #shows the form if not succesful, either empty or with error messagre


@login_required
def job_detail(request, pk): #gets job detail by job id
    job = get_object_or_404(Job, pk=pk) 
    return render(request, "jobs/job_detail.html", {"job": job})