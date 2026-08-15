from django.urls import path
from . import views

app_name = 'administration'

urlpatterns = [
    path('staff/', views.staff, name='staff'),
    path('roles/', views.roles, name='roles'),
    path('classes/', views.classes, name='classes'),
    path('settings/', views.settings, name='settings'),
    path('sessions/', views.sessions, name='sessions'),
]