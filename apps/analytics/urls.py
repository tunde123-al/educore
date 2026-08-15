from django.urls import path
from django.http import JsonResponse

# Simple placeholder view
def placeholder(request):
    return JsonResponse({
        'message': 'Analytics API is under development',
        'status': 'coming_soon'
    })

urlpatterns = [
    path('', placeholder, name='analytics_home'),
]