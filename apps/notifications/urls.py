from django.urls import path
from django.http import JsonResponse

def placeholder(request):
    return JsonResponse({
        'message': 'Notifications API is under development',
        'status': 'coming_soon'
    })

urlpatterns = [
    path('', placeholder, name='notifications_home'),
]