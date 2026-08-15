from django.shortcuts import render


def announcements(request):
    context = {'title': 'Announcements', 'recent_guardians': []}
    return render(request, 'partials/module_dashboard.html', context)

def announcement_create(request):
    context = {'title': 'Create Announcement', 'recent_guardians': []}
    return render(request, 'partials/module_dashboard.html', context)

def messages(request):
    context = {'title': 'Messages', 'recent_guardians': []}
    return render(request, 'partials/module_dashboard.html', context)

def parent(request):
    guardians = []
    try:
        from apps.students.models import Guardian
        guardians = list(Guardian.objects.all().order_by('-id')[:8])
    except ImportError:
        guardians = []
    context = {'title': 'Parent Communication', 'recent_guardians': guardians}
    return render(request, 'partials/module_dashboard.html', context)

def notifications(request):
    context = {'title': 'Notifications', 'recent_guardians': []}
    return render(request, 'partials/module_dashboard.html', context)