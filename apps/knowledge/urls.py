from django.urls import path
from . import views

app_name = 'knowledge'

urlpatterns = [
    # Dashboard
    path('', views.knowledge_dashboard, name='knowledge_dashboard'),
    
    # Knowledge Base
    path('base/<int:kb_id>/', views.knowledge_base_detail, name='knowledge_base_detail'),
    
    # Documents
    path('base/<int:kb_id>/upload/', views.upload_document, name='upload_document'),
    path('document/<int:doc_id>/delete/', views.delete_document, name='delete_document'),
    
    # Query endpoints
    path('ask/', views.ask_question, name='ask_question'),
    path('search/', views.search_knowledge, name='search_knowledge'),
    path('feedback/', views.question_feedback, name='question_feedback'),
    
    # Admin
    path('reindex-all/', views.reindex_all, name='reindex_all'),
    path('knowledge-bases/', views.get_knowledge_bases, name='get_knowledge_bases'),
]