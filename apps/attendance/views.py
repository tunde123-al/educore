from django.shortcuts import render
from django.utils import timezone
from apps.attendance.models import Attendance
from apps.students.models import Student
from django.db.models import Count


def daily(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    today = timezone.now().date()
    records = Attendance.objects.filter(date=today)
    if school:
        records = records.filter(student__school=school)
    present_count = records.filter(status='present').count()
    absent_count = records.filter(status='absent').count()
    total_records = records.count()
    attendance_rate = round((present_count / total_records * 100), 1) if total_records else 0

    context = {
        'title': 'Daily Attendance',
        'attendance_records': records.order_by('student__last_name')[:10],
        'present_count': present_count,
        'absent_count': absent_count,
        'total_records': total_records,
        'attendance_rate': attendance_rate,
    }
    return render(request, 'partials/module_dashboard.html', context)

def records(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    records = Attendance.objects.select_related('student').order_by('-date')
    if school:
        records = records.filter(student__school=school)
    present_count = records.filter(status='present').count()
    absent_count = records.filter(status='absent').count()
    late_count = records.filter(status='late').count()

    context = {
        'title': 'Attendance Records',
        'attendance_records': records[:15],
        'present_count': present_count,
        'absent_count': absent_count,
        'late_count': late_count,
    }
    return render(request, 'partials/module_dashboard.html', context)

def absence(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    records = Attendance.objects.select_related('student').order_by('-date')
    if school:
        records = records.filter(student__school=school)
    absences = records.filter(status='absent')[:10]
    context = {
        'title': 'Absence Tracking',
        'attendance_records': absences,
        'absent_count': absences.count(),
    }
    return render(request, 'partials/module_dashboard.html', context)

def reports(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    records = Attendance.objects.select_related('student').order_by('-date')
    if school:
        records = records.filter(student__school=school)
    present_count = records.filter(status='present').count()
    absent_count = records.filter(status='absent').count()
    late_count = records.filter(status='late').count()
    context = {
        'title': 'Attendance Reports',
        'attendance_records': records[:15],
        'present_count': present_count,
        'absent_count': absent_count,
        'late_count': late_count,
    }
    return render(request, 'partials/module_dashboard.html', context)