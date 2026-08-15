from decimal import Decimal, InvalidOperation
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from .models import Fee, FeeAssignment, StudentFee, FeePayment
from apps.students.models import Student
from apps.core.models import Class, School, AcademicYear, Term
from .utils import generate_receipt_pdf

@login_required
def fee_list(request):
    fees = Fee.objects.select_related('school').all().order_by('-academic_year', 'term')
    context = {
        'fees': fees,
        'schools': School.objects.all(),
        'academic_years': AcademicYear.objects.all(),
        'terms': Term.objects.all(),
        'current_school': request.GET.get('school', ''),
        'current_academic_year': request.GET.get('academic_year', ''),
        'current_term': request.GET.get('term', ''),
    }
    return render(request, 'finance/fee_list.html', context)

@login_required
def assign_fees(request):
    if request.method == 'POST':
        fee_id = request.POST.get('fee')
        assignment_type = request.POST.get('assignment_type')
        fee = get_object_or_404(Fee, id=fee_id)

        FeeAssignment.objects.create(
            fee=fee,
            assignment_type=assignment_type,
            target_class_id=request.POST.get('target_class') if assignment_type == 'CLASS' else None,
            target_level=request.POST.get('target_level') if assignment_type == 'LEVEL' else ''
        )

        students = Student.objects.filter(status='ACTIVE')
        if assignment_type == 'CLASS':
            students = students.filter(current_class_id=request.POST.get('target_class'))
        elif assignment_type == 'LEVEL':
            students = students.filter(current_class__name=request.POST.get('target_level'))

        for student in students:
            StudentFee.objects.get_or_create(
                student=student,
                fee=fee,
                defaults={
                    'amount_owed': fee.amount,
                    'due_date': fee.due_date
                }
            )

        messages.success(request, f'Fee assigned to {students.count()} students successfully!')
        return redirect('finance:fee_list')

    fees = Fee.objects.all()
    classes = Class.objects.all()
    return render(request, 'finance/assign_fees.html', {
        'fees': fees,
        'classes': classes,
    })

@login_required
def mark_paid(request, student_fee_id):
    student_fee = get_object_or_404(StudentFee, id=student_fee_id)
    from django.utils import timezone
    student_fee.is_paid = True
    student_fee.paid_date = timezone.now().date()
    student_fee.save()
    messages.success(request, f'Payment recorded for {student_fee.student.full_name()}')
    return redirect('students:student_profile', student_id=student_fee.student.id)

@login_required
def outstanding_fees(request):
    outstanding = StudentFee.objects.filter(is_paid=False).select_related('student', 'fee')

    students_data = []
    seen_students = set()
    for fee in outstanding:
        if fee.student_id in seen_students:
            continue
        seen_students.add(fee.student_id)
        student_fees = outstanding.filter(student=fee.student)
        total_owed = student_fees.aggregate(total=Sum('amount_owed'))['total'] or 0
        students_data.append({
            'student': fee.student,
            'fees': student_fees,
            'total_owed': total_owed,
        })

    context = {
        'students_data': students_data,
        'total_outstanding': outstanding.aggregate(total=Sum('amount_owed'))['total'] or 0,
        'debtors_count': len(students_data),
    }
    return render(request, 'finance/outstanding_fees.html', context)

@login_required
def payment_list(request):
    payments = FeePayment.objects.select_related('student', 'student_fee', 'student_fee__fee').order_by('-payment_date')
    students = Student.objects.select_related('current_class', 'school').all().order_by('first_name', 'last_name')
    if request.GET.get('student'):
        student_id = request.GET.get('student')
        payments = payments.filter(student_id=student_id)
    if request.GET.get('method'):
        payments = payments.filter(payment_method=request.GET.get('method'))
    context = {
        'payments': payments,
        'students': students,
        'current_student': request.GET.get('student', ''),
        'current_method': request.GET.get('method', ''),
        'title': 'Fee Payments',
    }
    return render(request, 'finance/payment_list.html', context)

@login_required
def fee_add(request):
    if request.method == 'POST':
        school_id = request.POST.get('school')
        name = request.POST.get('name', '').strip()
        fee_type = request.POST.get('fee_type')
        amount = request.POST.get('amount')
        academic_year = request.POST.get('academic_year')
        term = request.POST.get('term')
        due_date = request.POST.get('due_date')

        if not all([school_id, name, fee_type, amount, academic_year, term, due_date]):
            messages.error(request, 'Please complete all required fee details.')
            return redirect('finance:fee_add')

        school = get_object_or_404(School, id=school_id)
        fee, created = Fee.objects.get_or_create(
            school=school,
            name=name,
            academic_year=academic_year,
            term=int(term),
            defaults={
                'fee_type': fee_type,
                'amount': Decimal(amount),
                'due_date': due_date,
            }
        )

        if not created:
            fee.fee_type = fee_type
            fee.amount = Decimal(amount)
            fee.due_date = due_date
            fee.save()
            messages.info(request, f'Fee "{fee.name}" updated successfully.')
        else:
            messages.success(request, f'Fee "{fee.name}" added successfully.')
        return redirect('finance:fee_list')

    context = {
        'schools': School.objects.all(),
        'academic_years': AcademicYear.objects.all(),
        'terms': Term.objects.all(),
    }
    return render(request, 'finance/fee_add.html', context)

@login_required
def fee_edit(request, fee_id):
    fee = get_object_or_404(Fee, id=fee_id)
    if request.method == 'POST':
        fee.school_id = request.POST.get('school')
        fee.name = request.POST.get('name', '').strip()
        fee.fee_type = request.POST.get('fee_type')
        fee.amount = Decimal(request.POST.get('amount'))
        fee.academic_year = request.POST.get('academic_year')
        fee.term = int(request.POST.get('term'))
        fee.due_date = request.POST.get('due_date')
        fee.save()
        messages.success(request, f'Fee "{fee.name}" updated successfully.')
        return redirect('finance:fee_list')

    context = {
        'fee': fee,
        'schools': School.objects.all(),
        'academic_years': AcademicYear.objects.all(),
        'terms': Term.objects.all(),
    }
    return render(request, 'finance/fee_edit.html', context)

@login_required
def fee_delete(request, fee_id):
    fee = get_object_or_404(Fee, id=fee_id)
    if request.method == 'POST':
        fee_name = fee.name
        fee.delete()
        messages.success(request, f'Fee "{fee_name}" deleted successfully.')
        return redirect('finance:fee_list')
    return redirect('finance:fee_list')

@login_required
def payment_detail(request, payment_id):
    payment = get_object_or_404(FeePayment.objects.select_related('student', 'student_fee', 'student_fee__fee'), id=payment_id)
    return render(request, 'finance/payment_detail.html', {'payment': payment})

@login_required
def get_student_fees(request):
    student_id = request.GET.get('student_id')
    if not student_id:
        return JsonResponse([], safe=False)
    fees = StudentFee.objects.filter(student_id=student_id, is_paid=False).select_related('fee')
    data = [{
        'id': fee.id,
        'name': fee.fee.name,
        'amount': float(fee.amount_owed),
        'due_date': fee.due_date.isoformat(),
    } for fee in fees]
    return JsonResponse(data, safe=False)

@login_required
def add_payment(request):
    students = Student.objects.select_related('current_class', 'school').all().order_by('first_name', 'last_name')
    selected_student_id = request.GET.get('student')
    student_fees = StudentFee.objects.none()
    if selected_student_id:
        student_fees = StudentFee.objects.filter(student_id=selected_student_id, is_paid=False).select_related('fee')

    if request.method == 'POST':
        student_id = request.POST.get('student')
        student_fee_id = request.POST.get('student_fee')
        amount_paid = request.POST.get('amount_paid')
        payment_method = request.POST.get('payment_method')
        transaction_reference = request.POST.get('transaction_reference')
        notes = request.POST.get('notes', '')

        try:
            amount = Decimal(amount_paid)
        except (TypeError, InvalidOperation, ValueError):
            messages.error(request, 'Enter a valid payment amount.')
            return redirect('finance:add_payment')

        student = get_object_or_404(Student, id=student_id)
        student_fee = None
        if student_fee_id:
            student_fee = get_object_or_404(StudentFee, id=student_fee_id, student=student)
            if student_fee.is_paid:
                messages.error(request, 'This fee has already been paid.')
                return redirect('finance:add_payment')
            if amount > Decimal(str(student_fee.amount_owed)):
                messages.error(request, 'Amount paid cannot exceed the outstanding fee balance.')
                return redirect('finance:add_payment')

        payment = FeePayment.objects.create(
            student=student,
            student_fee=student_fee,
            fee=student_fee.fee if student_fee else None,
            amount_paid=amount,
            payment_method=payment_method,
            transaction_reference=transaction_reference,
            notes=notes,
        )

        if student_fee:
            student_fee.is_paid = Decimal(str(student_fee.amount_owed)) <= amount
            if student_fee.is_paid:
                student_fee.paid_date = payment.payment_date.date()
            student_fee.save()

        messages.success(request, f'Payment recorded successfully. Receipt: {payment.receipt_number}')
        return redirect('finance:payment_list')

    context = {
        'students': students,
        'student_fees': student_fees,
        'selected_student_id': selected_student_id,
        'title': 'Record Payment',
    }
    return render(request, 'finance/add_payment.html', context)

@login_required
def download_receipt(request, payment_id):
    payment = get_object_or_404(FeePayment.objects.select_related('student', 'student_fee', 'student_fee__fee'), id=payment_id)
    pdf_bytes = generate_receipt_pdf(payment)
    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="receipt_{payment.receipt_number}.pdf"'
    return response

@login_required
def expenses(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    payments = FeePayment.objects.filter(student__school=school).order_by('-id') if school else FeePayment.objects.all().order_by('-id')
    context = {'title': 'Expenses', 'recent_guardians': list(payments[:8]), 'class_count': Class.objects.filter(school=school).count() if school else Class.objects.count()}
    return render(request, 'partials/module_dashboard.html', context)

@login_required
def financial_reports(request):
    school = request.user.school if getattr(request.user, 'school', None) else None
    payments = FeePayment.objects.filter(student__school=school).order_by('-id') if school else FeePayment.objects.all().order_by('-id')
    context = {'title': 'Financial Reports', 'recent_guardians': list(payments[:8]), 'class_count': Class.objects.filter(school=school).count() if school else Class.objects.count()}
    return render(request, 'partials/module_dashboard.html', context)