from collections import defaultdict

from profiles.models import JobSeekerProfile


def applicant_pins(recruiter):
    ## story 19: one pin per person who applied to this recruiter's jobs, coordinates only (no names)
    ## left out: applicants with no pin, and applicants who turned show_location off (privacy, story 5)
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


## story 19: groups the pins into clusters so the map shows "12 applicants here" instead of 12 dots
## pins are grouped by rounding to 1 decimal place (a grid of roughly 7-mile squares)
## each cluster sits at the average position of its pins, with how many applicants are in it
def applicant_clusters(recruiter):
    groups = defaultdict(list)
    for pin in applicant_pins(recruiter):
        cell = (round(pin["latitude"], 1), round(pin["longitude"], 1))
        groups[cell].append(pin)

    return [
        {
            "lat": sum(p["latitude"] for p in pins) / len(pins),
            "lng": sum(p["longitude"] for p in pins) / len(pins),
            "count": len(pins),
        }
        for pins in groups.values()
    ]
