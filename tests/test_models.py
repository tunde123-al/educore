"""
Model Tests
"""

import pytest
from django.core.exceptions import ValidationError
from apps.students.models import Student, Guardian
from apps.academics.models import Score, Subject
from apps.core.models import School, Class


@pytest.mark.django_db
class TestModels:
    """Test core models"""
    
    def test_student_creation(self, student):
        """Test student model creation"""
        assert student.full_name() == "Test Student"
        assert student.admission_number == "ADM2024001"
        assert student.status == "ACTIVE"
    
    def test_guardian_creation(self, guardian):
        """Test guardian model creation"""
        assert guardian.full_name() == "John Doe"
        assert guardian.email == "john@example.com"
        assert guardian.relationship == "FATHER"
    
    def test_school_creation(self, school):
        """Test school model creation"""
        assert school.name == "Test School"
        assert school.registration_number == "TS-2024-001"
    
    def test_class_creation(self, school):
        """Test class model creation"""
        class_obj = Class.objects.create(
            school=school,
            name="JSS1",
            academic_year="2024/2025",
            capacity=40
        )
        assert class_obj.name == "JSS1"
        assert class_obj.capacity == 40
    
    def test_score_validation(self, student):
        """Test score model validation"""
        subject = Subject.objects.create(
            name="Mathematics",
            code="MTH01"
        )
        
        # Valid score
        score = Score.objects.create(
            student=student,
            subject=subject,
            school_class=student.current_class,
            term=1,
            academic_year="2024/2025",
            ca_test1=15,
            ca_test2=15,
            assignment=5,
            exam=50
        )
        assert score.total == 85
        assert score.grade == 'A'
        
        # Invalid CA total should raise validation error
        with pytest.raises(ValidationError):
            score.ca_test1 = 25
            score.clean()
    
    def test_user_roles(self, user, admin_user):
        """Test user roles"""
        assert user.role == "TEACHER"
        assert admin_user.role == "ADMIN"
        assert admin_user.is_staff is True