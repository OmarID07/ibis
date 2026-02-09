from django.urls import path
from . import views
# from . import views, adminview
# from.adminview import *

app_name = "geoint"
    
urlpatterns = [
    path('',views.home, name='home'),
    
]