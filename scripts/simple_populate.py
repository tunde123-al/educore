"""
Simple script to populate EduCore with test data.
Run with: python manage.py shell < scripts/simple_populate.py
Or: python -c "import os; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings'); import django; django.setup(); exec(open('scripts/simple_populate.py').read())"
"""

from django.contrib.auth.models import User
from apps.core.models import School, AcademicYear, Term, Class, Subject
from apps.students.models import Student, Guardian
from apps.academics.models import Score
from apps.finance.models import Fee, StudentFee
from datetime import datetime, date

print("Creating test data...")

# Create School
school, _ = School.objects.get_or_create(
    name='Test School',
    defaults={
        'address': '123 Main Street',
        'phone': '0801234567',
        'email': 'school@test.com'
    }
)
print(f"✓ School: {school.name}")

# Create Academic Year
academic_year, _ = AcademicYear.objects.get_or_create(
    name='2024/2025',
    defaults={'is_current': True}
)
print(f"✓ Academic Year: {academic_year.name}")

# Create Terms
for term_num in [1, 2, 3]:
    term, _ = Term.objects.get_or_create(
        academic_year=academic_year,
        term=term_num,
        defaults={'is_current': term_num == 1}
    )
    print(f"✓ Term: {term}")

# Create Classes
class_levels = ['JSS1', 'JSS2', 'JSS3', 'SS1', 'SS2', 'SS3']
classes = {}
for level in class_levels:
    cls, _ = Class.objects.get_or_create(
        school=school,
        name=level,
        academic_year=academic_year
    )
    classes[level] = cls
    print(f"✓ Class: {cls}")

# Create Subjects
subjects_data = [
    ('English Language', 'ENG'),
    ('Mathematics', 'MATH'),
    ('Science', 'SCI'),
    ('Social Studies', 'SS'),
    ('Physical Education', 'PE'),
]
subjects = {}
for name, code in subjects_data:
    subject, _ = Subject.objects.get_or_create(
        name=name,
        code=code
    )
    subjects[code] = subject
    print(f"✓ Subject: {subject}")

# Create Guardians and Students
guardians_data = [
    ('John', 'Doe', 'john@example.com', '0801111111', 'FATHER'),
    ('Jane', 'Smith', 'jane@example.com', '0802222222', 'MOTHER'),
    ('Mike', 'Johnson', 'mike@example.com', '0803333333', 'GUARDIAN'),
]

students = []
for i, (fname, lname, email, phone, rel) in enumerate(guardians_data):
    guardian, _ = Guardian.objects.get_or_create(
        first_name=fname,
        last_name=lname,
        defaults={
            'email': email,
            'phone': phone,
            'address': f'{i+1} Test Street',
            'relationship': rel
        }
    )
    
    student, _ = Student.objects.get_or_create(
        admission_number=f'STU00{i+1}',
        defaults={
            'first_name': f'Student{i+1}',
            'last_name': lname,
            'date_of_birth': date(2010, 1, 1),
            'gender': 'M' if i % 2 == 0 else 'F',
            'school': school,
            'current_class': classes['JSS1'],
            'guardian': guardian,
            'address': f'{i+1} Student Street',
            'phone': f'0809{i}11111',
            'email': f'student{i+1}@test.com'
        }
    )
    students.append(student)
    print(f"✓ Student: {student.full_name()} ({student.admission_number})")

# Create Scores for the first student
if students:
    for subject in subjects.values():
        for term_num in [1, 2, 3]:
            score, _ = Score.objects.get_or_create(
                student=students[0],
                subject=subject,
                school_class=classes['JSS1'],
                term=term_num,
                academic_year=academic_year.name,
                defaults={
                    'ca_test1': 10 + term_num,
                    'ca_test2': 8 + term_num,
                    'assignment': 3,
                    'exam': 40 + (term_num * 5)
                }
            )
    print(f"✓ Scores created for {students[0].full_name()}")

# Create Fees
fee, _ = Fee.objects.get_or_create(
    school=school,
    name='Tuition Fee',
    fee_type='TUITION',
    academic_year=academic_year.name,
    term=1,
    defaults={
        'amount': 50000.00,
        'due_date': date(2024, 9, 30)
    }
)
print(f"✓ Fee: {fee}")

# Assign Fee to students
for student in students:
    student_fee, _ = StudentFee.objects.get_or_create(
        student=student,
        fee=fee,
        defaults={
            'amount_owed': fee.amount,
            'due_date': fee.due_date,
            'is_paid': False
        }
    )

print("\n✓ Test data created successfully!")
