import time
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculations_url = reverse('calculation-list')

    def test_get_endpoint(self):
        Calculation.objects.create(operand1=10.0, operator='+', operand2=5.0, result=15.0)
        response = self.client.get(self.calculations_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['result'], 15.0)

    def test_get_endpoint_detail(self):
        calculation = Calculation.objects.create(operand1=10.0, operator='+', operand2=5.0, result=15.0)
        detail_url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.0)

    def test_get_endpoint_detail_not_found(self):
        detail_url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_post_endpoint(self):
        data = {'operand1': 10.0, 'operator': '+', 'operand2': 5.0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 15.0)

    def test_post_endpoint_division_by_zero(self):
        data = {'operand1': 10.0, 'operator': '/', 'operand2': 0.0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Division by zero is not allowed.", response.data['non_field_errors'])

    def test_post_endpoint_invalid_operator(self):
        data = {'operand1': 10.0, 'operator': '$', 'operand2': 5.0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_put_endpoint(self):
        calculation = Calculation.objects.create(operand1=10.0, operator='+', operand2=5.0, result=15.0)
        detail_url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        data = {'operand1': 20.0, 'operator': '*', 'operand2': 2.0}
        response = self.client.put(detail_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 40.0)

    def test_put_endpoint_not_found(self):
        detail_url = reverse('calculation-detail', kwargs={'pk': 999})
        data = {'operand1': 20.0, 'operator': '*', 'operand2': 2.0}
        response = self.client.put(detail_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_delete_endpoint(self):
        calculation = Calculation.objects.create(operand1=10.0, operator='+', operand2=5.0, result=15.0)
        detail_url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_delete_endpoint_not_found(self):
        detail_url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_addition_operation(self):
        data = {'operand1': 10, 'operator': '+', 'operand2': 5}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 15.0)

    def test_division_operation(self):
        data = {'operand1': 25.0, 'operator': '/', 'operand2': 2.0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 12.5)

    def test_reject_division_by_zero(self):
        data = {'operand1': 10, 'operator': '/', 'operand2': 0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Division by zero is not allowed.', response.data['non_field_errors'])

    def test_reject_unsupported_operand_type(self):
        data = {'operand1': 10, 'operator': '+', 'operand2': 'abc'}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('A valid number is required.', response.data['operand2'])

    def test_process_valid_integer_input(self):
        data = {'operand1': 123, 'operator': '+', 'operand2': 0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['operand1'], 123.0)  # Expects float back

        calculation = Calculation.objects.last()
        self.assertEqual(calculation.operand1, 123.0)

    def test_process_valid_decimal_input(self):
        data = {'operand1': 3.14, 'operator': '+', 'operand2': 0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['operand1'], 3.14)

        calculation = Calculation.objects.last()
        self.assertEqual(calculation.operand1, 3.14)

    def test_reject_non_numeric_input(self):
        data = {'operand1': 'abc', 'operator': '+', 'operand2': 0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('A valid number is required.', response.data['operand1'])


    def test_successful_reset_of_data_registers(self):
        Calculation.objects.create(operand1=10.0, operator='+', operand2=5.0, result=15.0)

        data = {'operand1': 0, 'operator': '+', 'operand2': 0}
        response = self.client.post(self.calculations_url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        calculation = Calculation.objects.last()
        self.assertEqual(calculation.operand1, 0)
        self.assertEqual(calculation.operand2, 0)

    def test_multiple_clear_operations_result_in_zeroed_registers(self):
        data1 = {'operand1': 0, 'operator': '+', 'operand2': 0}
        response1 = self.client.post(self.calculations_url, data1, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)

        calculation1 = Calculation.objects.last()
        self.assertEqual(calculation1.operand1, 0)
        self.assertEqual(calculation1.operand2, 0)

        data2 = {'operand1': 0, 'operator': '+', 'operand2': 0}
        response2 = self.client.post(self.calculations_url, data2, format='json')
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)

        calculation2 = Calculation.objects.last()
        self.assertEqual(calculation2.operand1, 0)
        self.assertEqual(calculation2.operand2, 0)


    def test_addition_with_decimal_numbers(self):
        data = {'operand1': 12.34, 'operator': '+', 'operand2': 56.78}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 69.12)

    def test_multiplication_with_decimal_numbers(self):
        data = {'operand1': 3.14, 'operator': '*', 'operand2': 2.5}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.85)

        calculation = Calculation.objects.last()
        self.assertEqual(calculation.operand1, 3.14)
        self.assertEqual(calculation.operand2, 2.5)
        self.assertEqual(calculation.result, 7.85)

    def test_division_by_zero_with_decimal_numbers(self):
        data = {'operand1': 10.5, 'operator': '/', 'operand2': 0.0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Division by zero is not allowed.', response.data['non_field_errors'])

    def test_invalid_decimal_input(self):
        data = {'operand1': 'abc', 'operator': '+', 'operand2': 12.34}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('A valid number is required.', response.data['operand1'])

    def test_process_valid_integer_input_keyboard(self):
        data = {'operand1': 123, 'operator': '+', 'operand2': 0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['operand1'], 123.0)

        calculation = Calculation.objects.last()
        self.assertEqual(calculation.operand1, 123.0)

    def test_process_valid_decimal_input_keyboard(self):
        data = {'operand1': 45.67, 'operator': '+', 'operand2': 0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['operand1'], 45.67)

        calculation = Calculation.objects.last()
        self.assertEqual(calculation.operand1, 45.67)

    def test_reject_non_numeric_input_keyboard(self):
        data = {'operand1': 'abc', 'operator': '+', 'operand2': 0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('A valid number is required.', response.data['operand1'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_reject_input_with_invalid_characters_keyboard(self):
        data = {'operand1': '123$45', 'operator': '+', 'operand2': 0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('A valid number is required.', response.data['operand1'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_successful_calculation_response_time(self):
        start_time = time.time()
        data = {'operand1': 100, 'operator': '+', 'operand2': 200}
        response = self.client.post(self.calculations_url, data, format='json')
        end_time = time.time()

        response_time = end_time - start_time
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 300.0)
        self.assertLess(response_time, 0.5)  #Within 500ms


    def test_rejection_of_invalid_input_division_by_zero(self):
        data = {'operand1': 10, 'operator': '/', 'operand2': 0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Division by zero is not allowed.', response.data['non_field_errors'])


    def test_execute_valid_division(self):
        data = {'operand1': 10, 'operator': '/', 'operand2': 2}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_execute_division_with_large_numbers(self):
        data = {'operand1': 1000000000, 'operator': '/', 'operand2': 2}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 500000000.0)

    def test_reject_division_by_zero_error_handling(self):
        data = {'operand1': 10, 'operator': '/', 'operand2': 0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Division by zero is not allowed.', response.data['non_field_errors'])

    def test_reject_division_with_invalid_input_types(self):
        data = {'operand1': 'abc', 'operator': '/', 'operand2': 'def'}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('A valid number is required.', response.data['operand1'])
        self.assertIn('A valid number is required.', response.data['operand2'])


    def test_calculate_sum_within_performance_budget(self):
        start_time = time.time()
        data = {'operand1': 1000, 'operator': '+', 'operand2': 2000}
        response = self.client.post(self.calculations_url, data, format='json')
        end_time = time.time()
        response_time = end_time - start_time

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 3000.0)
        self.assertLess(response_time, 0.2)  # Within 200ms







    def test_process_calculation_with_large_integers(self):
        data = {'operand1': 999999999999999999, 'operator': '+', 'operand2': 1}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 1000000000000000000.0)

    def test_process_calculation_with_large_decimal_numbers(self):
        data = {'operand1': 999999999999999999.99, 'operator': '-', 'operand2': 0.01}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 999999999999999999.98)


    def test_reject_division_by_zero_reliability(self):
        data = {'operand1': 10, 'operator': '/', 'operand2': 0}
        response = self.client.post(self.calculations_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Division by zero is not allowed.', response.data['non_field_errors'])