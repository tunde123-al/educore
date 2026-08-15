from django.urls import path
from . import views
from . import views_parent

app_name = 'chatbot'  # This sets the namespace

urlpatterns = [
    # Admin/Staff views
    path('', views.chatbot_page, name='chatbot'),
    path('send/', views.send_message, name='send'),
    path('conversation/<int:conversation_id>/', views.get_conversation, name='conversation'),
    path('conversation/<int:conversation_id>/delete/', views.delete_conversation, name='delete'),
    path('clear/<int:conversation_id>/', views.clear_conversation, name='clear'),
    path('feedback/', views.provide_feedback, name='feedback'),
    path('conversations/', views.get_conversations, name='conversations'),
    
    # Parent Assistant URLs
    path('parent/', views_parent.parent_assistant, name='parent_assistant'),
    path('parent/send/', views_parent.parent_send_message, name='parent_send'),
    path('parent/conversation/<int:conversation_id>/', views_parent.parent_conversation_detail, name='parent_conversation'),
    path('parent/conversations/', views_parent.parent_conversations, name='parent_conversations'),
    path('parent/student-details/', views_parent.student_details, name='parent_student_details'),
]