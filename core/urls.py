from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('auth/', include('core.admin_urls')),
    path('admin/', admin.site.urls),
    path('account/', include('apps.accounts.urls')),
    path('', include('apps.students.urls')),
    path('academics/', include('apps.academics.urls')),
    path('finance/', include('apps.finance.urls')),
    path('attendance/', include('apps.attendance.urls', namespace='attendance')),
    path('reports/', include('apps.reports.urls', namespace='reports')),
    path('communication/', include('apps.communication.urls', namespace='communication')),
    path('administration/', include('apps.administration.urls', namespace='administration')),
    path('api/ai/', include('apps.ai.urls')),
    path('chatbot/', include('apps.chatbot.urls', namespace='chatbot')),
    path('knowledge/', include('apps.knowledge.urls')),
    path('automation/', include('apps.automation.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)