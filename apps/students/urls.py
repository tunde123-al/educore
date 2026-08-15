from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    # Existing
    path('', views.dashboard, name='dashboard'),
    path('enrollment/', views.student_enrollment, name='enrollment'),
    path('profile/<int:student_id>/', views.student_profile, name='student_profile'),
    path('detail/<int:student_id>/', views.student_profile, name='detail'),

    # New student sub‑menu placeholders
    path('list/', views.student_list, name='list'),
path('edit/<int:student_id>/', views.edit_student, name='edit_student'),
path('delete/<int:student_id>/', views.delete_student, name='delete_student'),
    path('admissions/', views.admissions, name='admissions'),
    path('profiles/', views.student_profiles, name='profiles'),
    path('guardians/', views.guardians, name='guardians'),
    path('insights/', views.student_insights, name='insights'),
]