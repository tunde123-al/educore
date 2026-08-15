from django.shortcuts import render


def academic(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    students = []
    try:
        from apps.students.models import Student
        students = list(Student.objects.filter(school=school).order_by('-enrollment_date')[:8]) if school else list(Student.objects.all().order_by('-enrollment_date')[:8])
    except ImportError:
        students = []
    context = {'title': 'Academic Reports', 'recent_students': students}
    return render(request, 'partials/module_dashboard.html', context)

def financial(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    fees = []
    try:
        from apps.finance.models import StudentFee
        fees = list(StudentFee.objects.filter(student__school=school).order_by('-id')[:8]) if school else list(StudentFee.objects.all().order_by('-id')[:8])
    except ImportError:
        fees = []
    context = {'title': 'Financial Reports', 'recent_guardians': fees}
    return render(request, 'partials/module_dashboard.html', context)

def attendance_report(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    records = []
    try:
        from apps.attendance.models import Attendance
        records = list(Attendance.objects.filter(student__school=school).order_by('-date')[:10]) if school else list(Attendance.objects.all().order_by('-date')[:10])
    except ImportError:
        records = []
    context = {'title': 'Attendance Reports', 'attendance_records': records}
    return render(request, 'partials/module_dashboard.html', context)

def students(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    students = []
    try:
        from apps.students.models import Student
        students = list(Student.objects.filter(school=school).order_by('-enrollment_date')[:8]) if school else list(Student.objects.all().order_by('-enrollment_date')[:8])
    except ImportError:
        students = []
    context = {'title': 'Student Reports', 'recent_students': students}
    return render(request, 'partials/module_dashboard.html', context)

def performance(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    students = []
    try:
        from apps.students.models import Student
        students = list(Student.objects.filter(school=school).order_by('-enrollment_date')[:8]) if school else list(Student.objects.all().order_by('-enrollment_date')[:8])
    except ImportError:
        students = []
    context = {'title': 'School Performance', 'recent_students': students}
    return render(request, 'partials/module_dashboard.html', context)

def generate(request):
    context = {'title': 'Generate Report', 'recent_students': []}
    return render(request, 'partials/module_dashboard.html', context)