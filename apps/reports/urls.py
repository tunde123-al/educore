from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('academic/', views.academic, name='academic'),
    path('financial/', views.financial, name='financial'),
    path('attendance/', views.attendance_report, name='attendance'),
    path('students/', views.students, name='students'),
    path('performance/', views.performance, name='performance'),
    path('generate/', views.generate, name='generate'),   # <-- FIX for Quick Add
]