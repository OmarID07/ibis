from django.urls import path
from . import views

app_name = "green_garden"

urlpatterns = [
    path("", views.home, name="home"),
    path("contact/", views.contact, name="contact"),
    path("stations/", views.stations_api, name="stations_api"),
]
