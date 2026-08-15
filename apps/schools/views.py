from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
python manage.py shell < scripts/populate_dummy_data.py
from apps.academics.models import Score
from apps.core.models import Subject, Class
from apps.students.models import Student, Guardian, StudentGuardian
from apps.academics.models import Score, Subject
from apps.finance.models import FeePayment
from datetime import datetime

@login_required
def dashboard(request):
    """Main dashboard view showing summary statistics"""
    total_students = Student.objects.filter(status='ACTIVE').count()
    total_classes = Class.objects.count()
    recent_students = Student.objects.order_by('-created_at')[:10]
    
    context = {
        'total_students': total_students,
        'total_classes': total_classes,
        'recent_students': recent_students,
    }
    return render(request, 'students/dashboard.html', context)

@login_required
@transaction.atomic
def student_enrollment(request):
    """Handle new student enrollment with guardian assignment"""
    if request.method == 'POST':
        try:
            # Create student
            student = Student.objects.create(
                first_name=request.POST['first_name'],
                last_name=request.POST['last_name'],
                date_of_birth=request.POST['date_of_birth'],
                gender=request.POST['gender'],
                admission_number=request.POST['admission_number'],
                school_id=request.POST['school'],
                current_class_id=request.POST['current_class'],
                address=request.POST['address'],
                phone=request.POST.get('phone', ''),
                email=request.POST.get('email', ''),
            )
            
            # Create or link guardians
            guardian_data = {
                'first_name': request.POST['guardian_first_name'],
                'last_name': request.POST['guardian_last_name'],
                'email': request.POST['guardian_email'],
                'phone': request.POST['guardian_phone'],
                'address': request.POST['guardian_address'],
                'occupation': request.POST.get('guardian_occupation', ''),
                'relationship': request.POST['guardian_relationship'],
            }
            
            guardian, created = Guardian.objects.get_or_create(
                email=guardian_data['email'],
                defaults=guardian_data
            )
            
            StudentGuardian.objects.create(
                student=student,
                guardian=guardian,
                is_emergency_contact=True,
                can_receive_reports=True
            )
            
            messages.success(request, f'Student {student.full_name()} enrolled successfully!')
            return redirect('students:student_profile', student_id=student.id)
            
        except Exception as e:
            messages.error(request, f'Error enrolling student: {str(e)}')
            return redirect('students:enrollment')
    
    # GET request - show enrollment form
    classes = Class.objects.all()
    schools = School.objects.all()
    return render(request, 'students/enrollment.html', {
        'classes': classes,
        'schools': schools,
    })

@login_required
def student_detail(request, student_id):
    """Display detailed information about a specific student"""
    student = get_object_or_404(Student, id=student_id)
    payments = FeePayment.objects.filter(student=student).order_by('-payment_date')
    
    context = {
        'student': student,
        'payments': payments,
    }
    return render(request, 'students/student_detail.html', context)

@login_required
def report_card(request, student_id):
    """Generate and display a student's report card"""
    student = get_object_or_404(Student, id=student_id)
    scores = Score.objects.filter(student=student).select_related('subject')
    
    # Calculate totals and positions
    subjects_data = []
    total_score = 0
    
    for score in scores:
        ca_total = score.ca_test1 + score.ca_test2 + score.assignment
        exam_score = score.exam
        total = ca_total + exam_score
        
        # Determine grade
        if total >= 70:
            grade = 'A'
        elif total >= 60:
            grade = 'B'
        elif total >= 50:
            grade = 'C'
        elif total >= 45:
            grade = 'D'
        elif total >= 40:
            grade = 'E'
        else:
            grade = 'F'
        
        subjects_data.append({
            'subject': score.subject,
            'ca_test1': score.ca_test1,
            'ca_test2': score.ca_test2,
            'assignment': score.assignment,
            'ca_total': ca_total,
            'exam': exam_score,
            'total': total,
            'grade': grade,
        })
        
        total_score += total
    
    # Calculate position in class
    all_students = Student.objects.filter(current_class=student.current_class)
    student_scores = []
    
    for s in all_students:
        s_scores = Score.objects.filter(student=s)
        s_total = sum([sc.ca_test1 + sc.ca_test2 + sc.assignment + sc.exam for sc in s_scores])
        student_scores.append((s.id, s_total))
    
    # Sort by total score (highest first)
    student_scores.sort(key=lambda x: x[1], reverse=True)
    
    # Find current student's position
    position = 1
    for i, (sid, _) in enumerate(student_scores, 1):
        if sid == student.id:
            position = i
            break
    
    context = {
        'student': student,
        'subjects_data': subjects_data,
        'total_score': total_score,
        'position': position,
        'total_students': len(student_scores),
    }
    return render(request, 'students/report_card.html', context)