from django.urls import path
from . import views

app_name = 'academics'

urlpatterns = [
    # Existing views
    path('class/<int:class_id>/results/<int:term>/<str:academic_year>/', views.class_result, name='class_result'),
    path('report-card/<int:student_id>/<int:term>/<str:academic_year>/', views.report_card, name='report_card'),
    path('report-card/<int:student_id>/<int:term>/<str:academic_year>/download/', views.download_report_card, name='download_report_card'),
    path('scores/', views.score_list, name='score_list'),
    path('scores/add/', views.add_score, name='add_score'),
    path('scores/<int:score_id>/edit/', views.edit_score, name='edit_score'),
    path('scores/<int:score_id>/delete/', views.delete_score, name='delete_score'),

    # New sidebar placeholders
    path('subjects/', views.subject_list, name='subject_list'),
    path('classes-subjects/', views.class_subject_list, name='class_subject_list'),
    path('timetable/', views.timetable, name='timetable'),
    path('assignments/', views.assignments, name='assignments'),
    path('exams/', views.exams, name='exams'),
    path('results/', views.results, name='results'),
    path('lesson-planning/', views.lesson_planning, name='lesson_planning'),
]