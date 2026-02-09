from django.urls import path
from . import views


app_name = "account"

urlpatterns = [
    path('accounts/',views.adminpage, name='adminpage'),
    path('login/', views.login_view, name='login_view'),
    path('register/', views.register, name='register'),
    path('forget/', views.forget, name='forget'),
    path('logout/', views.logoutView, name='logout'),
]