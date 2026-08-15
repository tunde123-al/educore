"""
Test Configuration
"""

import pytest
from django.test import Client
from django.contrib.auth import get_user_model
from apps.core.models import School
from apps.students.models import Student, Guardian

User = get_user_model()


@pytest.fixture
def client():
    return Client()


@pytest.fixture
def school():
    return School.objects.create(
        name="Test School",
        address="Test Address",
        phone="+234 123 456 7890",
        email="test@school.com",
        registration_number="TS-2024-001"
    )


@pytest.fixture
def user(school):
    return User.objects.create_user(
        username="testuser",
        password="testpass123",
        email="test@user.com",
        school=school,
        role="TEACHER"
    )


@pytest.fixture
def admin_user(school):
    return User.objects.create_user(
        username="admin",
        password="adminpass123",
        email="admin@school.com",
        school=school,
        role="ADMIN",
        is_staff=True
    )


@pytest.fixture
def guardian(school):
    return Guardian.objects.create(
        first_name="John",
        last_name="Doe",
        email="john@example.com",
        phone="+234 123 456 7890",
        address="Test Address",
        relationship="FATHER"
    )


@pytest.fixture
def student(school, guardian):
    return Student.objects.create(
        first_name="Test",
        last_name="Student",
        date_of_birth="2010-01-01",
        gender="M",
        admission_number="ADM2024001",
        school=school,
        guardian=guardian,
        address="Test Address",
        status="ACTIVE"
    )


@pytest.fixture
def authenticated_client(client, user):
    client.login(username="testuser", password="testpass123")
    return client


@pytest.fixture
def admin_client(client, admin_user):
    client.login(username="admin", password="adminpass123")
    return client