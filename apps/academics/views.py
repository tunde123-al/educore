from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.http import HttpResponse
from io import BytesIO
import datetime

from apps.core.models import Class, Subject, AcademicYear
from apps.students.models import Student
from apps.configuration.services import ConfigurationService
from .models import Score
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch


@login_required
def class_result(request, class_id, term, academic_year):
    school_class = get_object_or_404(Class, id=class_id)
    students = Student.objects.filter(current_class=school_class, status='ACTIVE')
    subjects = Subject.objects.all()

    results = []
    for student in students:
        student_scores = []
        total = 0
        for subject in subjects:
            try:
                score = Score.objects.get(
                    student=student,
                    subject=subject,
                    term=term,
                    academic_year=academic_year
                )
                student_scores.append({
                    'subject': subject,
                    'score': score.total,
                    'grade': score.grade,
                })
                total += score.total
            except Score.DoesNotExist:
                student_scores.append({
                    'subject': subject,
                    'score': '-',
                    'grade': '-',
                })

        results.append({
            'student': student,
            'scores': student_scores,
            'total': total,
        })

    # Calculate positions
    results.sort(key=lambda x: x['total'], reverse=True)
    for i, result in enumerate(results, 1):
        result['position'] = i

    context = {
        'class': school_class,
        'term': term,
        'academic_year': academic_year,
        'results': results,
        'subjects': subjects,
    }
    return render(request, 'academics/class_result.html', context)


@login_required
def report_card(request, student_id, term, academic_year):
    student = get_object_or_404(Student, id=student_id)
    scores = Score.objects.filter(
        student=student,
        term=term,
        academic_year=academic_year
    ).select_related('subject')

    # Calculate total score
    total_score = sum(score.total for score in scores) if scores.exists() else 0

    # Calculate position in class
    class_students = Student.objects.filter(
        current_class=student.current_class,
        status='ACTIVE'
    )
    class_results = []
    for s in class_students:
        s_scores = Score.objects.filter(
            student=s,
            term=term,
            academic_year=academic_year
        )
        s_total = sum(score.total for score in s_scores) if s_scores.exists() else 0
        class_results.append((s.id, s_total))

    class_results.sort(key=lambda x: x[1], reverse=True)
    position = 1
    for i, (sid, _) in enumerate(class_results, 1):
        if sid == student.id:
            position = i
            break

    # Country‑aware template selection
    school = student.school
    config = ConfigurationService(school)
    country_code = school.country.code.lower() if school.country else 'ng'
    template_name = f'academics/report_card_{country_code}.html'

    context = {
        'student': student,
        'scores': scores,
        'term': term,
        'academic_year': academic_year,
        'total': total_score,
        'position': position,
        'total_students': len(class_results),
    }
    return render(request, template_name, context)


@login_required
def download_report_card(request, student_id, term, academic_year):
    student = get_object_or_404(Student, id=student_id)
    scores = Score.objects.filter(
        student=student,
        term=term,
        academic_year=academic_year
    ).select_related('subject')

    # Calculate position
    class_students = Student.objects.filter(
        current_class=student.current_class,
        status='ACTIVE'
    )
    class_results = []
    for s in class_students:
        s_scores = Score.objects.filter(
            student=s,
            term=term,
            academic_year=academic_year
        )
        s_total = sum(score.total for score in s_scores) if s_scores.exists() else 0
        class_results.append((s.id, s_total))

    class_results.sort(key=lambda x: x[1], reverse=True)
    position = 1
    for i, (sid, _) in enumerate(class_results, 1):
        if sid == student.id:
            position = i
            break

    # Generate PDF
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Header
    p.setFont("Helvetica-Bold", 16)
    p.drawString(1 * inch, height - 1 * inch, student.school.name)

    p.setFont("Helvetica-Bold", 14)
    p.drawString(1 * inch, height - 1.5 * inch, "STUDENT REPORT CARD")

    p.setFont("Helvetica", 12)
    p.drawString(1 * inch, height - 2 * inch, f"Academic Year: {academic_year} | Term: {term}")

    # Student Details
    p.drawString(1 * inch, height - 2.5 * inch, f"Name: {student.full_name()}")
    p.drawString(1 * inch, height - 2.8 * inch, f"Admission No: {student.admission_number}")
    p.drawString(1 * inch, height - 3.1 * inch, f"Class: {student.current_class}")

    # Scores Table
    y = height - 3.8 * inch
    p.setFont("Helvetica-Bold", 10)
    p.drawString(1 * inch, y, "Subject")
    p.drawString(3 * inch, y, "CA (40)")
    p.drawString(4 * inch, y, "Exam (60)")
    p.drawString(5 * inch, y, "Total")
    p.drawString(6 * inch, y, "Grade")

    y -= 0.3 * inch
    p.setFont("Helvetica", 10)

    for score in scores:
        p.drawString(1 * inch, y, score.subject.name)
        p.drawString(3 * inch, y, str(score.ca_total))
        p.drawString(4 * inch, y, str(score.exam))
        p.drawString(5 * inch, y, str(score.total))
        p.drawString(6 * inch, y, score.grade)
        y -= 0.25 * inch

    # Total and Position
    y -= 0.3 * inch
    p.setFont("Helvetica-Bold", 12)
    total_score = sum(score.total for score in scores) if scores.exists() else 0
    p.drawString(1 * inch, y, f"Grand Total: {total_score}/600")
    y -= 0.3 * inch
    p.drawString(1 * inch, y, f"Class Position: {position} out of {len(class_results)}")

    # Grading Scale
    y -= 0.8 * inch
    p.setFont("Helvetica-Bold", 10)
    p.drawString(1 * inch, y, "GRADING SCALE:")
    y -= 0.2 * inch
    p.setFont("Helvetica", 8)
    p.drawString(1 * inch, y, "A1: 75-100 | B2: 70-74 | B3: 65-69 | C4: 60-64 | C5: 55-59 | C6: 50-54 | D7: 45-49 | E8: 40-44 | F9: 0-39")

    # Signatures
    y -= 0.6 * inch
    p.line(1 * inch, y, 3 * inch, y)
    p.line(4 * inch, y, 6 * inch, y)
    y -= 0.2 * inch
    p.drawString(1 * inch, y, "Class Teacher")
    p.drawString(4 * inch, y, "Principal")

    p.showPage()
    p.save()

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="report_card_{student.admission_number}_T{term}_{academic_year}.pdf"'

    return response


@login_required
def score_list(request):
    """List all scores with filtering options"""
    scores = Score.objects.all().select_related('student', 'subject', 'school_class')

    # Filter by student
    student_id = request.GET.get('student')
    if student_id:
        scores = scores.filter(student_id=student_id)

    # Filter by term
    term = request.GET.get('term')
    if term:
        scores = scores.filter(term=term)

    # Filter by academic year
    academic_year = request.GET.get('academic_year')
    if academic_year:
        scores = scores.filter(academic_year=academic_year)

    students = Student.objects.all()
    academic_years = AcademicYear.objects.all()

    context = {
        'scores': scores,
        'students': students,
        'academic_years': academic_years,
        'selected_student': student_id,
        'selected_term': term,
        'selected_academic_year': academic_year,
    }
    return render(request, 'academics/score_list.html', context)


@login_required
def edit_score(request, score_id):
    """Edit a score entry"""
    score = get_object_or_404(Score, id=score_id)

    if request.method == 'POST':
        score.ca_test1 = int(request.POST.get('ca_test1', 0))
        score.ca_test2 = int(request.POST.get('ca_test2', 0))
        score.assignment = int(request.POST.get('assignment', 0))
        score.exam = int(request.POST.get('exam', 0))

        try:
            score.save()
            messages.success(request, f'Score for {score.student.full_name()} in {score.subject.name} updated!')
            return redirect('academics:score_list')
        except Exception as e:
            messages.error(request, f'Error saving score: {str(e)}')

    context = {'score': score}
    return render(request, 'academics/edit_score.html', context)


@login_required
def add_score(request):
    """Add a new score entry"""
    if request.method == 'POST':
        student_id = request.POST.get('student')
        subject_id = request.POST.get('subject')
        term = request.POST.get('term')
        academic_year = request.POST.get('academic_year')

        student = get_object_or_404(Student, id=student_id)
        subject = get_object_or_404(Subject, id=subject_id)

        # Check if score already exists
        score, created = Score.objects.get_or_create(
            student=student,
            subject=subject,
            school_class=student.current_class,
            term=term,
            academic_year=academic_year,
            defaults={
                'ca_test1': int(request.POST.get('ca_test1', 0)),
                'ca_test2': int(request.POST.get('ca_test2', 0)),
                'assignment': int(request.POST.get('assignment', 0)),
                'exam': int(request.POST.get('exam', 0)),
            }
        )

        if not created:
            score.ca_test1 = int(request.POST.get('ca_test1', 0))
            score.ca_test2 = int(request.POST.get('ca_test2', 0))
            score.assignment = int(request.POST.get('assignment', 0))
            score.exam = int(request.POST.get('exam', 0))
            score.save()
            messages.info(request, f'Score for {student.full_name()} updated!')
        else:
            messages.success(request, f'Score for {student.full_name()} added!')

        return redirect('academics:score_list')

    students = Student.objects.filter(status='ACTIVE')
    subjects = Subject.objects.all()
    academic_years = AcademicYear.objects.all()

    context = {
        'students': students,
        'subjects': subjects,
        'academic_years': academic_years,
    }
    return render(request, 'academics/add_score.html', context)


@login_required
@require_POST
def delete_score(request, score_id):
    """Delete a score entry"""
    score = get_object_or_404(Score, id=score_id)
    student_name = score.student.full_name()
    subject_name = score.subject.name
    score.delete()
    messages.success(request, f'Score deleted for {student_name} in {subject_name}')
    return redirect('academics:score_list')
# ========== PLACEHOLDER VIEWS FOR SIDEBAR ==========

def subject_list(request):
    return render(request, 'academics/placeholder.html', {'title': 'Subjects'})

def class_subject_list(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    classes = Class.objects.filter(school=school) if school else Class.objects.all()
    subjects = Subject.objects.all()
    context = {
        'title': 'Classes & Subjects',
        'class_count': classes.count(),
        'subject_count': subjects.count(),
        'active_students': Student.objects.filter(school=school, status='ACTIVE').count() if school else Student.objects.filter(status='ACTIVE').count(),
        'classes': classes[:10],
        'subjects': subjects[:10],
    }
    return render(request, 'partials/module_dashboard.html', context)

def timetable(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    classes = Class.objects.filter(school=school) if school else Class.objects.all()
    subjects = Subject.objects.all()
    context = {
        'title': 'Timetable',
        'class_count': classes.count(),
        'subject_count': subjects.count(),
        'academic_year': AcademicYear.objects.filter(is_current=True).first(),
        'classes': classes[:10],
        'subjects': subjects[:10],
    }
    return render(request, 'partials/module_dashboard.html', context)

def assignments(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    classes = Class.objects.filter(school=school) if school else Class.objects.all()
    subjects = Subject.objects.all()
    context = {
        'title': 'Assignments',
        'class_count': classes.count(),
        'subject_count': subjects.count(),
        'classes': classes[:8],
        'subjects': subjects[:8],
    }
    return render(request, 'partials/module_dashboard.html', context)

def exams(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    classes = Class.objects.filter(school=school) if school else Class.objects.all()
    students = Student.objects.filter(school=school, status='ACTIVE') if school else Student.objects.filter(status='ACTIVE')
    context = {
        'title': 'Exams & Assessments',
        'class_count': classes.count(),
        'active_students': students.count(),
        'classes': classes[:8],
    }
    return render(request, 'partials/module_dashboard.html', context)

def results(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    students = Student.objects.filter(school=school, status='ACTIVE') if school else Student.objects.filter(status='ACTIVE')
    context = {
        'title': 'Results',
        'active_students': students.count(),
        'class_count': Class.objects.filter(school=school).count() if school else Class.objects.count(),
        'recent_students': students.order_by('-enrollment_date')[:8],
    }
    return render(request, 'partials/module_dashboard.html', context)

def lesson_planning(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    classes = Class.objects.filter(school=school) if school else Class.objects.all()
    subjects = Subject.objects.all()
    context = {
        'title': 'Lesson Planning',
        'class_count': classes.count(),
        'subject_count': subjects.count(),
        'classes': classes[:8],
        'subjects': subjects[:8],
    }
    return render(request, 'partials/module_dashboard.html', context)

def report_card_view(request, student_id, term, academic_year):
    # This may already exist; if not, use placeholder
    return render(request, 'academics/placeholder.html', {'title': f'Report Card for Student {student_id}'})

def download_report_card(request, student_id, term, academic_year):
    # Placeholder for PDF download
    return HttpResponse("PDF download placeholder", content_type='text/plain')