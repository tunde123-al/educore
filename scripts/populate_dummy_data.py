"""
Script to populate EduCore with dummy data for testing and development.
Run with: python manage.py shell < scripts/populate_dummy_data.py
"""

import os
import sys
import random
from datetime import datetime, timedelta
from decimal import Decimal

# Add the project root to sys.path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

import django
django.setup()

from django.contrib.auth.models import User
from apps.schools.models import School, Class, AcademicYear, Term
from apps.students.models import Student, Guardian, StudentGuardian
from apps.core.models import Subject, Class, School, AcademicYear, Term
from apps.academics.models import Score
from apps.finance.models import Fee, FeeAssignment, StudentFee, FeePayment

def clear_data():
    """Clear existing data"""
    print("Clearing existing data...")
    User.objects.filter(username__startswith='test_').delete()
    School.objects.all().delete()
    AcademicYear.objects.all().delete()
    Term.objects.all().delete()
    print("✓ Data cleared")

def create_academic_calendar():
    """Create academic years and terms"""
    print("\nCreating academic calendar...")
    
    academic_year = AcademicYear.objects.create(
        name='2024/2025',
        active=True
    )
    
    terms_data = [
        1,  # First Term
        2,  # Second Term
        3,  # Third Term
    ]
    
    terms = []
    for term_num in terms_data:
        term = Term.objects.create(
            academic_year=academic_year,
            number=term_num
        )
        terms.append(term)
    
    print(f"✓ Created {len(terms)} terms for {academic_year.name}")
    return academic_year, terms

def create_school():
    """Create a school"""
    print("\nCreating school...")
    
    school = School.objects.create(
        name="Demo School",
        motto="Excellence in Education",
        address="123 Education Avenue, Learning City",
        phone="08012345678",
        email="info@demoschool.edu.ng",
        registration_number=f"REG{random.randint(100000, 999999)}"
    )
    
    print(f"✓ Created school: {school.name}")
    return school

def create_classes(school, academic_year):
    """Create school classes"""
    print("\nCreating classes...")
    
    classes_data = [
        ('KG 1', 'KG'),
        ('Primary 1', 'PRY'),
        ('Primary 2', 'PRY'),
        ('Primary 3', 'PRY'),
        ('Secondary 1A', 'JSS'),
        ('Secondary 1B', 'JSS'),
        ('Secondary 2', 'SSS'),
    ]
    
    classes = []
    for name, level in classes_data:
        cls = Class.objects.create(
            school=school,
            name=name,
            level=level,
            academic_year=academic_year,
            capacity=40
        )
        classes.append(cls)
    
    print(f"✓ Created {len(classes)} classes")
    return classes

def create_subjects():
    """Create subjects"""
    print("\nCreating subjects...")
    
    subjects_data = [
        'English Language',
        'Mathematics',
        'Science',
        'Social Studies',
        'Physical Education',
        'Information Technology',
        'Literature in English',
        'Biology',
        'Chemistry',
        'Physics',
    ]
    
    subjects = []
    for name in subjects_data:
        subject = Subject.objects.create(name=name)
        subjects.append(subject)
    
    print(f"✓ Created {len(subjects)} subjects")
    return subjects

def create_users():
    """Create staff and admin users"""
    print("\nCreating users...")
    
    # Create superuser if not exists
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@educore.com', 'admin123')
        print("✓ Created superuser: admin")
    
    # Create staff users
    staff_users = [
        ('test_teacher1', 'Teacher One', 'teacher1@educore.com'),
        ('test_teacher2', 'Teacher Two', 'teacher2@educore.com'),
        ('test_staff', 'Office Staff', 'staff@educore.com'),
    ]
    
    users = []
    for username, name, email in staff_users:
        if not User.objects.filter(username=username).exists():
            first_name, last_name = name.split()
            user = User.objects.create_user(
                username=username,
                email=email,
                password='password123',
                first_name=first_name,
                last_name=last_name,
                is_staff=True,
                is_active=True
            )
            users.append(user)
    
    print(f"✓ Created {len(users)} staff users")
    return users

def create_guardians(num=10):
    """Create guardians"""
    print(f"\nCreating {num} guardians...")
    
    first_names = ['John', 'Mary', 'Ahmed', 'Chioma', 'Olabode', 'Fatima', 'David', 'Grace', 'Ibrahim', 'Adeola']
    last_names = ['Smith', 'Johnson', 'Okafor', 'Hassan', 'Williams', 'Akinade', 'Bello', 'Eze', 'Ibrahim', 'Okoro']
    
    guardians = []
    for i in range(num):
        guardian = Guardian.objects.create(
            first_name=random.choice(first_names),
            last_name=random.choice(last_names),
            relationship=['Father', 'Mother', 'Uncle', 'Aunt', 'Grandfather', 'Grandmother'][i % 6],
            phone=f"080{''.join([str(random.randint(0,9)) for _ in range(8)])}",
            email=f"guardian{i+1}@email.com",
            occupation=['Teacher', 'Business', 'Government', 'Healthcare', 'Retired', 'Unemployed'][i % 6],
            address="123 Main Street"
        )
        guardians.append(guardian)
    
    print(f"✓ Created {len(guardians)} guardians")
    return guardians

def create_students(school, classes, guardians, num_per_class=5):
    """Create students and assign to classes"""
    print(f"\nCreating students...")
    
    first_names = ['Chukwu', 'Adeyemi', 'Grace', 'Jamal', 'Zainab', 'David', 'Precious', 'Emmanuel', 'Blessing', 'Michael']
    last_names = ['Obi', 'Oluwaseun', 'Aminu', 'Hassan', 'Eze', 'Mensah', 'Adebayo', 'Johnson', 'Okoro', 'Smith']
    
    students = []
    student_count = 0
    admission_counter = 1000
    
    for cls in classes:
        for i in range(num_per_class):
            admission_counter += 1
            student = Student.objects.create(
                school=school,
                current_class=cls,
                first_name=random.choice(first_names),
                last_name=random.choice(last_names),
                date_of_birth=(datetime.now() - timedelta(days=random.randint(1825, 6205))).date(),
                gender=random.choice(['M', 'F']),
                admission_number=f"ADM{admission_counter}",
                address="123 Student Street",
                phone=f"080{''.join([str(random.randint(0,9)) for _ in range(8)])}",
                email=f"student{admission_counter}@demoschool.edu.ng"
            )
            students.append(student)
            student_count += 1
            
            # Assign guardians
            num_guardians = random.randint(1, 2)
            assigned_guardians = random.sample(guardians, min(num_guardians, len(guardians)))
            for guardian in assigned_guardians:
                StudentGuardian.objects.create(
                    student=student,
                    guardian=guardian,
                    is_primary=guardian == assigned_guardians[0]
                )
    
    print(f"✓ Created {student_count} students")
    return students

def create_fees(school, academic_year, term):
    """Create fees"""
    print("\nCreating fees...")
    
    fees_data = [
        ('Tuition', 'TUITION', Decimal('25000.00')),
        ('PTA Levy', 'PTA', Decimal('5000.00')),
        ('Sports Fee', 'SPORTS', Decimal('3000.00')),
        ('Library Fee', 'LIBRARY', Decimal('2000.00')),
        ('Lab Fee', 'LAB', Decimal('2000.00')),
    ]
    
    fees = []
    for name, fee_type, amount in fees_data:
        fee = Fee.objects.create(
            school=school,
            name=name,
            fee_type=fee_type,
            amount=amount,
            academic_year=academic_year,
            term=term,
            is_mandatory=True,
            due_date=(datetime.now() + timedelta(days=30)).date()
        )
        fees.append(fee)
    
    print(f"✓ Created {len(fees)} fees")
    return fees

def assign_student_fees(students, fees, academic_year, term):
    """Assign fees to students"""
    print(f"\nAssigning fees to {len(students)} students...")
    
    fee_assignments = []
    for student in students:
        for fee in fees:
            student_fee = StudentFee.objects.create(
                student=student,
                fee=fee,
                amount_owed=fee.amount,
                due_date=fee.due_date or (datetime.now() + timedelta(days=30)).date(),
                is_paid=False
            )
            fee_assignments.append(student_fee)
    
    print(f"✓ Assigned fees to {len(students)} students")
    return fee_assignments

def create_fee_payments(student_fees, num_payments=None):
    """Create some fee payments"""
    print("\nCreating fee payments...")
    
    if num_payments is None:
        num_payments = len(student_fees) // 3  # 1/3 of fees are paid
    
    paid_samples = random.sample(student_fees, min(num_payments, len(student_fees)))
    
    for student_fee in paid_samples:
        # Pay full amount
        payment = FeePayment.objects.create(
            student=student_fee.student,
            student_fee=student_fee,
            amount_paid=student_fee.amount_owed,
            payment_method=random.choice(['CASH', 'TRANSFER', 'POS']),
            transaction_reference=f"TXN{random.randint(100000, 999999)}",
            notes="Payment made"
        )
        student_fee.is_paid = True
        student_fee.save()
    
    print(f"✓ Created {len(paid_samples)} fee payments")
    return paid_samples

def create_scores(students, subjects, term):
    """Create academic scores"""
    print("\nCreating academic scores...")
    
    scores = []
    for student in students:
        # Assign 5 random subjects to each student
        assigned_subjects = random.sample(subjects, min(5, len(subjects)))
        
        for subject in assigned_subjects:
            score = Score.objects.create(
                student=student,
                subject=subject,
                exam_type=random.choice(['MIDTERM', 'FINAL', 'MOCK']),
                score=random.randint(40, 100),
                grade=random.choice(['A', 'B', 'C', 'D', 'F']),
                term=term,
                recorded_date=datetime.now().date()
            )
            scores.append(score)
    
    print(f"✓ Created {len(scores)} score records")
    return scores

def run():
    """Run all population functions"""
    print("\n" + "="*50)
    print("EduCore - Dummy Data Population")
    print("="*50)
    
    try:
        clear_data()
        
        academic_year, terms = create_academic_calendar()
        school = create_school()
        classes = create_classes(school, academic_year)
        subjects = create_subjects()
        users = create_users()
        
        guardians = create_guardians(num=15)
        students = create_students(school, classes, guardians, num_per_class=8)
        
        term = terms[0]  # First term
        fees = create_fees(school, academic_year, term)
        student_fees = assign_student_fees(students, fees, academic_year, term)
        payments = create_fee_payments(student_fees, num_payments=len(students) * 2)
        
        scores = create_scores(students, subjects, term)
        
        print("\n" + "="*50)
        print("✓ Data population completed successfully!")
        print("="*50)
        
        # Print summary
        print("\nData Summary:")
        print(f"  Academic Year: {academic_year.year}")
        print(f"  Terms: {len(terms)}")
        print(f"  School: {school.name}")
        print(f"  Classes: {len(classes)}")
        print(f"  Subjects: {len(subjects)}")
        print(f"  Staff Users: {len(users)}")
        print(f"  Guardians: {len(guardians)}")
        print(f"  Students: {len(students)}")
        print(f"  Fees: {len(fees)}")
        print(f"  Student Fees: {len(student_fees)}")
        print(f"  Payments: {len(payments)}")
        print(f"  Scores: {len(scores)}")
        
    except Exception as e:
        print(f"\n✗ Error during population: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    run()
