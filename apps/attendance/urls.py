from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('daily/', views.daily, name='daily'),
    path('records/', views.records, name='records'),
    path('absence/', views.absence, name='absence'),
    path('reports/', views.reports, name='reports'),
]