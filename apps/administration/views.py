from django.shortcuts import render
from apps.core.models import Class
from apps.students.models import Student


def staff(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    students = Student.objects.filter(school=school) if school else Student.objects.all()
    context = {'title': 'Staff & Teachers', 'active_students': students.filter(status='ACTIVE').count(), 'class_count': Class.objects.filter(school=school).count() if school else Class.objects.count()}
    return render(request, 'partials/module_dashboard.html', context)

def roles(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    students = Student.objects.filter(school=school) if school else Student.objects.all()
    context = {'title': 'Roles & Permissions', 'active_students': students.filter(status='ACTIVE').count(), 'class_count': Class.objects.filter(school=school).count() if school else Class.objects.count()}
    return render(request, 'partials/module_dashboard.html', context)

def classes(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    classes = Class.objects.filter(school=school) if school else Class.objects.all()
    context = {'title': 'Classes & Sections', 'class_count': classes.count(), 'classes': classes[:10]}
    return render(request, 'partials/module_dashboard.html', context)

def settings(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    students = Student.objects.filter(school=school) if school else Student.objects.all()
    context = {'title': 'School Settings', 'active_students': students.filter(status='ACTIVE').count(), 'class_count': Class.objects.filter(school=school).count() if school else Class.objects.count()}
    return render(request, 'partials/module_dashboard.html', context)

def sessions(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    classes = Class.objects.filter(school=school) if school else Class.objects.all()
    context = {'title': 'Academic Sessions', 'class_count': classes.count(), 'classes': classes[:10]}
    return render(request, 'partials/module_dashboard.html', context)