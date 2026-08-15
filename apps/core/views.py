from django.shortcuts import render, redirect
from django.views import View


def home(request):
    """Redirect to appropriate dashboard based on user authentication and role"""
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin_panel:dashboard')
        else:
            return redirect('students:dashboard')
    else:
        # Redirect unauthenticated users to login
        return redirect('admin_panel:login')


# Create your views here.
