from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from . import views_report_comment
from . import views_lesson_plan
from . import views_exam
from . import views_analytics

# Page views
from django.shortcuts import render

def lesson_plan_page(request):
    return render(request, 'ai/lesson_plan_generator.html')

def exam_page(request):
    return render(request, 'ai/exam_generator.html')

router = DefaultRouter()
router.register(r'chat', views.ChatViewSet, basename='chat')
router.register(r'embeddings', views.EmbeddingsViewSet, basename='embeddings')
router.register(r'search', views.SearchViewSet, basename='search')
router.register(r'documents', views.DocumentViewSet, basename='documents')

urlpatterns = [
    # Pages
    path('dashboard/', views_analytics.ai_dashboard, name='ai_dashboard'),
    path('lesson-plan/', lesson_plan_page, name='lesson_plan_generator'),
    path('exam-generator/', exam_page, name='exam_generator'),
    
    # API endpoints
    path('', include(router.urls)),
    path('providers/', views.get_providers, name='providers'),
    path('models/', views.get_models, name='models'),
    path('status/', views.get_status, name='status'),
    
    # Analytics API endpoints
    path('insights/', views_analytics.get_ai_insights, name='ai_insights'),
    path('performance-chart/', views_analytics.get_performance_chart_data, name='performance_chart'),
    path('revenue-chart/', views_analytics.get_revenue_chart_data, name='revenue_chart'),
    path('subject-performance/', views_analytics.get_subject_performance_data, name='subject_performance'),
    path('export-report/', views_analytics.export_ai_report, name='export_ai_report'),
    
    # Report Comment endpoints
    path('report-comment/generate/', views_report_comment.generate_report_comment_ajax, name='generate_report_comment'),
    path('report-comment/save/', views_report_comment.save_report_comment, name='save_report_comment'),
    
    # Lesson Plan endpoints
    path('lesson-plan/generate/', views_lesson_plan.generate_lesson_plan_ajax, name='generate_lesson_plan'),
    path('lesson-plan/download/', views_lesson_plan.download_lesson_plan_pdf, name='download_lesson_plan'),
    
    # Exam endpoints
    path('exam/generate/', views_exam.generate_exam_ajax, name='generate_exam'),
    path('exam/mcq/', views_exam.generate_mcq_ajax, name='generate_mcq'),
    path('exam/theory/', views_exam.generate_theory_ajax, name='generate_theory'),
]