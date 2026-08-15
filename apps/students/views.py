from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Avg, Q, F
from django.utils import timezone
from django.conf import settings as django_settings
from datetime import timedelta
from django.db import transaction

from apps.core.models import School, Class, AcademicYear, Term, Subject
from apps.students.models import Student, Guardian
from apps.finance.models import StudentFee, FeePayment
from apps.academics.models import Score
from django.contrib.auth import get_user_model

User = get_user_model()


# ---------- DASHBOARD (REAL-TIME DATA) ----------
@login_required
def dashboard(request):
    school = getattr(request.user, 'school', None)
    if school is None:
        school = request.user.get_school() if hasattr(request.user, 'get_school') else None
        if school is None and School.objects.count() == 1:
            school = School.objects.first()
    current_year = AcademicYear.objects.filter(is_current=True).first()
    current_term = Term.objects.filter(is_current=True).first()

    # ---- 1. STUDENTS (real-time) ----
    total_students = Student.objects.filter(school=school, status='ACTIVE').count()
    thirty_days_ago = timezone.now() - timedelta(days=30)
    new_students = Student.objects.filter(
        school=school,
        enrollment_date__gte=thirty_days_ago
    ).count()

    # ---- 2. RECENT ENROLLMENTS (real-time) ----
    recent_students = Student.objects.filter(school=school).order_by('-enrollment_date')[:10]

    # ---- 3. TEACHERS ----
    total_teachers = User.objects.filter(school=school, role='TEACHER', is_active=True).count()
    new_teachers = User.objects.filter(
        school=school,
        role='TEACHER',
        is_active=True,
        date_joined__gte=thirty_days_ago
    ).count()

    # ---- 4. FINANCE ----
    total_collected = StudentFee.objects.filter(
        student__school=school,
        is_paid=True
    ).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0

    total_outstanding = StudentFee.objects.filter(
        student__school=school,
        is_paid=False
    ).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0

    waived = 0  # implement if needed

    # Growth percentages
    prev_term = Term.objects.filter(academic_year=current_year, is_current=False).order_by('-term').first()
    if prev_term:
        prev_collected = StudentFee.objects.filter(
            student__school=school,
            is_paid=True,
            fee__term=prev_term.term,
            fee__academic_year=current_year.name
        ).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
        revenue_growth = ((total_collected - prev_collected) / prev_collected * 100) if prev_collected else 0

        prev_outstanding = StudentFee.objects.filter(
            student__school=school,
            is_paid=False,
            fee__term=prev_term.term,
            fee__academic_year=current_year.name
        ).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
        outstanding_change = ((total_outstanding - prev_outstanding) / prev_outstanding * 100) if prev_outstanding else 0
    else:
        revenue_growth = 0
        outstanding_change = 0

    # Students owing
    students_owing = StudentFee.objects.filter(
        student__school=school,
        is_paid=False
    ).values('student').distinct().count()

    # ---- 5. ATTENDANCE (if Attendance model exists) ----
    try:
        from apps.attendance.models import Attendance
        today = timezone.now().date()
        today_attendance = Attendance.objects.filter(student__school=school, date=today)
        present_count = today_attendance.filter(status='present').count()
        absent_count = today_attendance.filter(status='absent').count()
        late_count = today_attendance.filter(status='late').count()
        total_today = today_attendance.count()
        attendance_percentage = round((present_count / total_today * 100), 1) if total_today > 0 else 0
    except ImportError:
        attendance_percentage = 0
        present_count = 0
        absent_count = 0
        late_count = 0

    # ---- 6. ACADEMIC PERFORMANCE per CLASS ----
    if current_year:
        classes = Class.objects.filter(school=school, academic_year=current_year)
    else:
        classes = Class.objects.filter(school=school)

    performance_labels = []
    performance_data = []
    for cls in classes:
        scores = Score.objects.filter(
            school_class=cls,
            academic_year=current_year.name if current_year else None,
            term=current_term.term if current_term else 1
        ).annotate(total_score=F('ca_test1') + F('ca_test2') + F('assignment') + F('exam'))
        avg = scores.aggregate(average=Avg('total_score'))['average'] or 0
        performance_labels.append(cls.name)
        performance_data.append(round(avg, 1))

    # ---- 7. REVENUE CHART ----
    months = []
    revenue_data = []
    for i in range(6):
        month_start = timezone.now().replace(day=1) - timedelta(days=30 * i)
        month_end = month_start + timedelta(days=32)
        month_end = month_end.replace(day=1)
        month_total = FeePayment.objects.filter(
            student__school=school,
            payment_date__gte=month_start,
            payment_date__lt=month_end
        ).aggregate(Sum('amount_paid'))['amount_paid__sum'] or 0
        months.append(month_start.strftime('%b'))
        revenue_data.append(month_total / 1000000)  # in millions

    months.reverse()
    revenue_data.reverse()

    context = {
        # KPI Cards
        'total_students': total_students,
        'new_students': new_students,
        'total_teachers': total_teachers,
        'new_teachers': new_teachers,
        'currency_symbol': django_settings.CURRENCY_SYMBOL,
        'total_revenue': f"{total_collected:,.0f}",
        'revenue_growth': round(revenue_growth, 1),
        'outstanding_fees': f"{total_outstanding:,.0f}",
        'outstanding_change': round(outstanding_change, 1),

        # Fee details
        'collected_amount': f"{total_collected:,.0f}",
        'outstanding_amount': f"{total_outstanding:,.0f}",
        'waived_amount': f"{waived:,.0f}",
        'collected_amount_value': float(total_collected),
        'outstanding_amount_value': float(total_outstanding),
        'waived_amount_value': float(waived),

        # Attendance
        'attendance_percentage': attendance_percentage,
        'present_count': present_count,
        'absent_count': absent_count,
        'late_count': late_count,

        # Academic Performance
        'performance_labels': performance_labels,
        'performance_data': performance_data,

        # Revenue Chart
        'revenue_months': months,
        'revenue_data': revenue_data,

        # Recent Enrollments (real-time)
        'recent_students': recent_students,
        'students_owing': students_owing,
    }

    return render(request, 'dashboard.html', context)


# ---------- STUDENT ENROLLMENT ----------
@login_required
@transaction.atomic
def student_enrollment(request):
    if request.method == 'POST':
        admission_number = request.POST.get('admission_number', '').strip()

        # Check duplicate admission number
        if Student.objects.filter(admission_number=admission_number).exists():
            messages.error(request, f'Student with admission number "{admission_number}" already exists.')
            classes = Class.objects.all()
            schools = School.objects.all()
            return render(request, 'students/enrollment.html', {
                'classes': classes,
                'schools': schools,
            })

        guardian_email = request.POST.get('guardian_email', '').strip()
        guardian = Guardian.objects.filter(email=guardian_email).first()
        if not guardian:
            guardian = Guardian.objects.create(
                first_name=request.POST['guardian_first_name'],
                last_name=request.POST['guardian_last_name'],
                email=guardian_email,
                phone=request.POST['guardian_phone'],
                address=request.POST['guardian_address'],
                relationship=request.POST['guardian_relationship']
            )

        student = Student.objects.create(
            first_name=request.POST['first_name'],
            last_name=request.POST['last_name'],
            date_of_birth=request.POST['date_of_birth'],
            gender=request.POST['gender'],
            admission_number=admission_number,
            school_id=request.POST['school'],
            current_class_id=request.POST['current_class'],
            guardian=guardian,
            address=request.POST['address'],
            phone=request.POST.get('phone', ''),
            email=request.POST.get('email', ''),
            photo=request.FILES.get('photo')
        )

        messages.success(request, f'Student {student.full_name()} enrolled successfully!')
        return redirect('students:student_profile', student_id=student.id)

    classes = Class.objects.all()
    schools = School.objects.all()
    return render(request, 'students/enrollment.html', {
        'classes': classes,
        'schools': schools,
    })


# ---------- STUDENT PROFILE ----------
@login_required
def student_profile(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    scores = Score.objects.filter(student=student).select_related('subject')
    fees = StudentFee.objects.filter(student=student)

    terms_data = {}
    for score in scores:
        key = f"{score.academic_year}_T{score.term}"
        if key not in terms_data:
            terms_data[key] = {
                'academic_year': score.academic_year,
                'term': score.term,
                'scores': [],
                'total': 0
            }
        terms_data[key]['scores'].append(score)
        terms_data[key]['total'] += score.total

    context = {
        'student': student,
        'terms_data': terms_data.values(),
        'fees': fees,
        'total_paid': fees.filter(is_paid=True).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0,
        'total_outstanding': fees.filter(is_paid=False).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0,
    }
    return render(request, 'students/profile.html', context)


# ---------- STUDENT LIST ----------
@login_required
def student_list(request):
    students = Student.objects.all().select_related('current_class', 'school')
    return render(request, 'students/student_list.html', {'students': students})


# ---------- EDIT STUDENT ----------
@login_required
@transaction.atomic
def edit_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    if request.method == 'POST':
        student.first_name = request.POST.get('first_name')
        student.last_name = request.POST.get('last_name')
        student.date_of_birth = request.POST.get('date_of_birth')
        student.gender = request.POST.get('gender')
        student.admission_number = request.POST.get('admission_number')
        student.address = request.POST.get('address')
        student.phone = request.POST.get('phone', '')
        student.email = request.POST.get('email', '')
        student.status = request.POST.get('status')
        student.school_id = request.POST.get('school')
        student.current_class_id = request.POST.get('current_class')
        if request.FILES.get('photo'):
            student.photo = request.FILES.get('photo')
        student.save()
        messages.success(request, 'Student updated successfully!')
        return redirect('students:student_profile', student_id=student.id)

    schools = School.objects.all()
    classes = Class.objects.all()
    return render(request, 'students/edit_student.html', {
        'student': student,
        'schools': schools,
        'classes': classes,
    })


# ---------- DELETE STUDENT ----------
@login_required
def delete_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    if request.method == 'POST':
        student.delete()
        messages.success(request, 'Student deleted successfully!')
        return redirect('students:student_list')
    return redirect('students:student_list')


# ---------- PLACEHOLDER VIEWS ----------
def profile(request):
    return render(request, 'placeholder.html', {'title': 'My Profile'})

def settings(request):
    return render(request, 'placeholder.html', {'title': 'Settings'})

@login_required
def admissions(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    students = Student.objects.filter(school=school) if school else Student.objects.all()
    active_students = students.filter(status='ACTIVE').count()
    new_students = students.filter(enrollment_date__gte=timezone.now() - timedelta(days=30)).count()
    recent_enrollments = students.order_by('-enrollment_date')[:8]
    class_breakdown = students.values('current_class__name').annotate(count=Count('id')).order_by('-count')[:8]

    context = {
        'title': 'Admissions',
        'active_students': active_students,
        'new_students': new_students,
        'recent_enrollments': recent_enrollments,
        'class_count': Class.objects.filter(school=school).count() if school else Class.objects.count(),
        'class_breakdown': class_breakdown,
    }
    return render(request, 'partials/module_dashboard.html', context)

@login_required
def student_profiles(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    students = Student.objects.filter(school=school).select_related('current_class') if school else Student.objects.all().select_related('current_class')
    context = {
        'title': 'Student Profiles',
        'total_students': students.count(),
        'active_students': students.filter(status='ACTIVE').count(),
        'class_count': Class.objects.filter(school=school).count() if school else Class.objects.count(),
        'guardians_count': Guardian.objects.filter(students__isnull=False).distinct().count(),
        'recent_students': students.order_by('-enrollment_date')[:8],
        'class_breakdown': students.values('current_class__name').annotate(count=Count('id')).order_by('-count')[:8],
    }
    return render(request, 'partials/module_dashboard.html', context)

@login_required
def guardians(request):
    guardians = Guardian.objects.all()
    students_with_guardians = Student.objects.filter(guardian__isnull=False).count()
    context = {
        'title': 'Guardians & Parents',
        'guardians_count': guardians.count(),
        'students_with_guardians': students_with_guardians,
        'recent_guardians': guardians.order_by('-id')[:8],
    }
    return render(request, 'partials/module_dashboard.html', context)

@login_required
def student_insights(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    students = Student.objects.filter(school=school) if school else Student.objects.all()
    attendance_count = 0
    attendance_rate = 0
    try:
        from apps.attendance.models import Attendance
        today = timezone.now().date()
        attendance_records = Attendance.objects.filter(student__school=school, date=today) if school else Attendance.objects.filter(date=today)
        attendance_count = attendance_records.count()
        present_count = attendance_records.filter(status='present').count()
        attendance_rate = round((present_count / attendance_count * 100), 1) if attendance_count else 0
    except ImportError:
        attendance_rate = 0

    scores = []
    try:
        from apps.academics.models import Score
        scores = list(Score.objects.filter(student__school=school).select_related('student')) if school else list(Score.objects.all().select_related('student'))
    except ImportError:
        scores = []

    average_score = round(sum(score.total for score in scores) / len(scores), 1) if scores else 0
    top_students = [student for student in students.order_by('-id')[:6]]

    context = {
        'title': 'Student Insights',
        'attendance_rate': attendance_rate,
        'average_score': average_score,
        'top_students': top_students,
    }
    return render(request, 'partials/module_dashboard.html', context)