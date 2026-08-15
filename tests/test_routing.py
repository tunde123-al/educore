from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


class FinanceRoutingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='financeuser',
            password='testpass123',
            email='finance@example.com',
            role='ADMIN',
            is_staff=True,
        )

    def test_fee_list_page_loads(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('finance:fee_list'))
        self.assertEqual(response.status_code, 200)

    def test_outstanding_fees_page_loads(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('finance:outstanding_fees'))
        self.assertEqual(response.status_code, 200)

    def test_root_route_redirects_to_login_when_anonymous(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 302)
