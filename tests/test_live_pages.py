import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_admissions_page_renders_live_content(authenticated_client, student):
    response = authenticated_client.get(reverse('students:admissions'))

    assert response.status_code == 200
    content = response.content.decode()
    assert 'Admissions' in content
    assert 'Active students' in content


@pytest.mark.django_db
def test_attendance_pages_render_live_content(authenticated_client, student):
    response = authenticated_client.get(reverse('attendance:daily'))
    assert response.status_code == 200
    content = response.content.decode()
    assert 'Daily Attendance' in content

    response = authenticated_client.get(reverse('attendance:records'))
    assert response.status_code == 200
    content = response.content.decode()
    assert 'Attendance Records' in content
