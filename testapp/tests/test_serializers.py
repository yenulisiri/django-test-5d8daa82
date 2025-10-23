from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.valid_data = {
            'operand1': 10.0,
            'operator': '+',
            'operand2': 5.0,
        }
        self.invalid_data = {
            'operand1': 10.0,
            'operator': '/',
            'operand2': 0.0,
        }

    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.operand1, 10.0)
        self.assertEqual(calculation.operator, '+')
        self.assertEqual(calculation.operand2, 5.0)
        self.assertEqual(calculation.result, 15.0)
        self.assertIsNone(calculation.error)

    def test_serializer_invalid_data(self):
        serializer = CalculationSerializer(data=self.invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("Division by zero is not allowed.", serializer.errors['non_field_errors'])

    def test_serializer_create_with_error(self):
        data = {'operand1': 10.0, 'operator': '/', 'operand2': 0.0}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())  # Validation happens in validate method
        calculation = serializer.save()
        self.assertIsNone(calculation.result)
        self.assertEqual(str(calculation.error), "Division by zero is not allowed.")

    def test_serializer_create_with_valid_data(self):
        data = {'operand1': 10.0, 'operator': '+', 'operand2': 5.0}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 15.0)
        self.assertIsNone(calculation.error)