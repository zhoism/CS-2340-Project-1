from django.contrib import admin
from django.urls import include, path

from accounts.views import HomeView

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),  # login, logout, password views
    path("accounts/", include("accounts.urls")),  # signup
    path("profiles/", include("profiles.urls")),  # profiles: any urls with /profiles gets sent to profiles app

]

## admin, login, and signup pages so far. 