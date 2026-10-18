from django.urls import path

from . import views

app_name = "cart"

urlpatterns = [
    path("", views.cart, name="index"),
    path("add/<int:job_id>/", views.add, name="add"),
    path("remove/<int:job_id>/", views.remove, name="remove"),
]
