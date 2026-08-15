from django.urls import path
from . import views

app_name = 'communication'  # MUST be set

urlpatterns = [
    path('announcements/', views.announcements, name='announcements'),
    path('announcements/create/', views.announcement_create, name='announcement_create'),
    path('messages/', views.messages, name='messages'),
    path('parent/', views.parent, name='parent'),
    path('notifications/', views.notifications, name='notifications'),
]