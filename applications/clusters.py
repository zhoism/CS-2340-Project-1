from collections import Counter, defaultdict

from profiles.models import JobSeekerProfile


def applicant_pins(recruiter):
    ## story 19: one pin per person who applied to this recruiter's jobs: coordinates + the city they typed (no names)
    ## left out: applicants with no pin, and applicants who turned show_location off (privacy, story 5)
    ## pick the profiles by id first: someone who applied to two of my jobs is still one pin,
    ## and two people in the same city (same geocoded point) stay two pins
    applied = JobSeekerProfile.objects.filter(user__applications__job__posted_by=recruiter).values("pk")
    return list(
        JobSeekerProfile.objects
        .filter(
            pk__in=applied,
            show_location=True,
            latitude__isnull=False,
            longitude__isnull=False,
        )
        .values("latitude", "longitude", "location")
    )


## story 19: groups the pins into clusters so the map shows "12 applicants here" instead of 12 dots
## pins are grouped by rounding to the nearest half degree (a grid of roughly 35-mile squares, about one metro area)
## each cluster sits at the average position of its pins, named after the city most of them typed, biggest first
def applicant_clusters(recruiter):
    groups = defaultdict(list)
    for pin in applicant_pins(recruiter):
        cell = (round(pin["latitude"] * 2) / 2, round(pin["longitude"] * 2) / 2)
        groups[cell].append(pin)

    clusters = [
        {
            "lat": sum(p["latitude"] for p in pins) / len(pins),
            "lng": sum(p["longitude"] for p in pins) / len(pins),
            "count": len(pins),
            "label": Counter(p["location"] for p in pins).most_common(1)[0][0],
        }
        for pins in groups.values()
    ]
    clusters.sort(key=lambda c: c["count"], reverse=True)
    return clusters
