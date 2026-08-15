"""
Authentication Tests
"""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()


@pytest.mark.django_db
class TestAuthentication:
    """Test authentication endpoints"""
    
    def test_login(self, client, user):
        """Test user login"""
        response = client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        assert response.status_code == 302  # Redirect after login
        
    def test_login_failure(self, client):
        """Test login with invalid credentials"""
        response = client.post(reverse('login'), {
            'username': 'wronguser',
            'password': 'wrongpass'
        })
        assert response.status_code == 200
        assert 'Please enter a correct username' in str(response.content)
    
    def test_logout(self, authenticated_client):
        """Test user logout"""
        response = authenticated_client.get(reverse('logout'))
        assert response.status_code == 302

    def test_admin_login_page_uses_custom_template(self, client):
        """Test that the Django admin login screen is customized for this app."""
        response = client.get(reverse('admin:login') + '?next=/admin/')
        assert response.status_code == 200
        assert 'EduCore Admin Access' in response.content.decode()
    
    def test_jwt_obtain_token(self, user):
        """Test JWT token obtain"""
        client = APIClient()
        response = client.post(reverse('token_obtain_pair'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
    
    def test_jwt_refresh_token(self, user):
        """Test JWT token refresh"""
        client = APIClient()
        # Get token
        response = client.post(reverse('token_obtain_pair'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        refresh_token = response.data['refresh']
        
        # Refresh token
        response = client.post(reverse('token_refresh'), {
            'refresh': refresh_token
        })
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data