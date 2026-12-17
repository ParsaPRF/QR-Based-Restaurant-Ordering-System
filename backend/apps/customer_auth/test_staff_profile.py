from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

User = get_user_model()


class StaffProfileAPITests(APITestCase):
    def test_customer_is_denied(self):
        user = User.objects.create_user(
            phone_number='+989121234567',
        )
        self.client.force_authenticate(user=user)

        response = self.client.get(reverse('staff-profile'))

        self.assertEqual(response.status_code, 403)

    def test_kitchen_staff_can_read_profile(self):
        self.assert_staff_profile('KITCHEN')

    def test_service_staff_can_read_profile(self):
        self.assert_staff_profile('SERVICE')

    def test_manager_can_read_profile(self):
        self.assert_staff_profile('MANAGER')

    def assert_staff_profile(self, role):
        user = User.objects.create_user(
            phone_number=f'+98912{len(role):07d}',
            first_name='Test',
            last_name='Staff',
            staff_role=role,
        )
        self.client.force_authenticate(user=user)

        response = self.client.get(reverse('staff-profile'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['staff_role'], role)
        self.assertEqual(response.data['first_name'], 'Test')