from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_model_creation(self):
        calculation = Calculation.objects.create(
            operand1=10.0,
            operator='+',
            operand2=5.0,
            result=15.0
        )
        self.assertEqual(calculation.operand1, 10.0)
        self.assertEqual(calculation.operator, '+')
        self.assertEqual(calculation.operand2, 5.0)
        self.assertEqual(calculation.result, 15.0)

    def test_model_str_representation(self):
        calculation = Calculation.objects.create(
            operand1=10.0,
            operator='+',
            operand2=5.0,
            result=15.0
        )
        self.assertEqual(str(calculation), "10.0 + 5.0 = 15.0")