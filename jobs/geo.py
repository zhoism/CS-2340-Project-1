import math

EARTH_RADIUS_MILES = 3958.8


def distance_miles(lat1, lng1, lat2, lng2):
    """Straight-line distance over the Earth's surface (haversine formula), in miles."""
    lat1, lng1, lat2, lng2 = map(math.radians, (lat1, lng1, lat2, lng2))
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng / 2) ** 2
    return EARTH_RADIUS_MILES * 2 * math.asin(math.sqrt(a))


def jobs_within(jobs, lat, lng, miles):
    """Jobs pinned within `miles` of (lat, lng). Jobs with no pin are left out.
    Used by the distance filter (story 8) and the commute radius (story 9)."""
    return [
        job for job in jobs
        ## `is None`, because 0.0 is a real coordinate
        if job.latitude is not None and job.longitude is not None
        and distance_miles(lat, lng, job.latitude, job.longitude) <= miles
    ]
