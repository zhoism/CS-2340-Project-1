from profiles.models import JobSeekerProfile


def applicant_pins(recruiter):
    """Map pins for everyone who applied to this recruiter's jobs (story 19).
    One pin per applicant, coordinates only. Applicants with no pin or with
    show_location off are left out."""
    return list(
        JobSeekerProfile.objects
        .filter(
            user__applications__job__posted_by=recruiter,
            show_location=True,
            latitude__isnull=False,
            longitude__isnull=False,
        )
        .distinct()
        .values("latitude", "longitude")
    )
