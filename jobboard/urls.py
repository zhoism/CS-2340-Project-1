from django.contrib import admin
from django.urls import include, path
from accounts.views import HomeView
from django.conf.urls.static import static
from django.conf import settings

## admin, login, signup, profiles, jobs pages so far. 
urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),  # login, logout, password views
    path("accounts/", include("accounts.urls")),  # signup
    path("profiles/", include("profiles.urls")),  # profiles: any urls with /profiles gets sent to profiles app
    path("jobs/", include("jobs.urls")),  # any url starting /jobs goes to the jobs app
    path("applications/", include("applications.urls")), # any url starting /applications goes to applications app
    path("cart/", include("cart.urls")),  # story 10: job seeker cart
    path("reports/", include("reports.urls")), # story 24: reports
    path("messaging/", include("messaging.urls")), # story 14: messaging
    path("saved-searches/", include("saved_searches.urls")),  # story 16: saved candidate searches
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) # for pfp images
