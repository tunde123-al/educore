from django.urls import path
from . import views

app_name = 'automation'

urlpatterns = [
    path('', views.automation_dashboard, name='automation_dashboard'),
    path('run/<str:task_name>/', views.run_automation, name='run_automation'),
    path('job/<int:job_id>/', views.job_details, name='job_details'),
    path('messages/', views.message_log, name='message_log'),
    path('rules/', views.automation_rules, name='automation_rules'),
    path('status/', views.get_automation_status, name='automation_status'),
]