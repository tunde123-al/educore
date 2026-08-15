import os
import sys
import django

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

# Set Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from apps.core.models import School, AcademicYear, Term, Class, Subject
from apps.students.models import Student, Guardian
from datetime import date

def create_initial_data():
    print("Creating initial data for EduCore...")
    print(f"Project Root: {project_root}")
    
    # 1. Create School
    school, created = School.objects.get_or_create(
        name="Lagos Preparatory School",
        defaults={
            "address": "123 Victoria Island, Lagos",
            "phone": "+234 123 456 7890",
            "email": "info@lagosprep.edu.ng",
        }
    )
    if created:
        print(f"✓ Created school: {school.name}")
    else:
        print(f"ℹ School already exists: {school.name}")

    # 2. Create Academic Year
    year, created = AcademicYear.objects.get_or_create(
        name="2024/2025",
        defaults={"is_current": True}
    )
    if created:
        print(f"✓ Created academic year: {year.name}")
    
    # Set this as the current year if not already
    if not year.is_current:
        year.is_current = True
        year.save()

    # 3. Create Terms
    terms_created = 0
    for term_num in [1, 2, 3]:
        term, created = Term.objects.get_or_create(
            academic_year=year,
            term=term_num,
            defaults={"is_current": (term_num == 1)}
        )
        if created:
            terms_created += 1
            print(f"✓ Created term {term_num}")
    
    if terms_created == 0:
        print(f"ℹ Terms already exist")

    # 4. Create Classes
    classes_data = ['JSS1', 'JSS2', 'JSS3', 'SS1', 'SS2', 'SS3']
    classes_created = 0
    for class_name in classes_data:
        class_obj, created = Class.objects.get_or_create(
            school=school,
            name=class_name,
            academic_year=year
        )
        if created:
            classes_created += 1
            print(f"✓ Created class: {class_name}")
    
    if classes_created == 0:
        print(f"ℹ Classes already exist")

    # 5. Create Subjects
    subjects_data = [
        {"name": "Mathematics", "code": "MTH01"},
        {"name": "English Language", "code": "ENG01"},
        {"name": "Basic Science", "code": "SCI01"},
        {"name": "Social Studies", "code": "SST01"},
        {"name": "Computer Studies", "code": "CMP01"},
    ]
    
    subjects_created = 0
    for subject_data in subjects_data:
        subject, created = Subject.objects.get_or_create(
            code=subject_data["code"],
            defaults={"name": subject_data["name"]}
        )
        if created:
            subjects_created += 1
            print(f"✓ Created subject: {subject_data['name']}")
    
    if subjects_created == 0:
        print(f"ℹ Subjects already exist")

    # 6. Create Sample Students (Optional)
    first_class = Class.objects.filter(academic_year=year).first()
    
    if first_class and not Student.objects.exists():
        print("\nCreating sample students...")
        
        # Create a guardian first
        guardian, guardian_created = Guardian.objects.get_or_create(
            email="john.doe@email.com",
            defaults={
                "first_name": "John",
                "last_name": "Doe",
                "phone": "+234 800 111 2222",
                "address": "Lagos, Nigeria",
                "relationship": "FATHER"
            }
        )
        
        # Create students
        student_names = [
            ("Ade", "Ogunlesi"),
            ("Bola", "Adeyemi"),
            ("Chidi", "Okonkwo"),
            ("Dami", "Oluwaseun"),
            ("Emeka", "Nwosu"),
            ("Funmi", "Balogun"),
            ("Gbenga", "Ogunlana"),
            ("Hauwa", "Mohammed"),
            ("Ikenna", "Eze"),
            ("Jumoke", "Adebayo"),
        ]
        
        students_created = 0
        for i, (first_name, last_name) in enumerate(student_names, 1):
            student, created = Student.objects.get_or_create(
                admission_number=f"ADM2024{i:04d}",
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "date_of_birth": date(2015, 1, 1),
                    "gender": 'M' if i % 2 == 0 else 'F',
                    "school": school,
                    "current_class": first_class,
                    "guardian": guardian,
                    "address": "Lagos, Nigeria",
                    "status": 'ACTIVE'
                }
            )
            if created:
                students_created += 1
        
        if students_created > 0:
            print(f"✓ Created {students_created} sample students")
        else:
            print("ℹ Students already exist")
    else:
        print(f"ℹ Students already exist or no class found")

    print("\n" + "="*50)
    print("INITIAL DATA CREATED SUCCESSFULLY!")
    print("="*50)
    print(f"School: {school.name}")
    print(f"Academic Year: {year.name}")
    print(f"Terms: {Term.objects.count()}")
    print(f"Classes: {Class.objects.count()}")
    print(f"Subjects: {Subject.objects.count()}")
    print(f"Students: {Student.objects.count()}")
    print("="*50)
    print("\nYou can now access:")
    print(f"  - Dashboard: http://localhost:8000/")
    print(f"  - Admin Panel: http://localhost:8000/admin/")
    
    # Show class results URL
    first_class = Class.objects.first()
    if first_class:
        print(f"  - Class Results: http://localhost:8000/academics/class/{first_class.id}/results/1/2024/2025/")
    print("="*50)

if __name__ == "__main__":
    try:
        create_initial_data()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()