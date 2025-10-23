from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = ['id', 'operand1', 'operator', 'operand2', 'result', 'error']

    def validate(self, data):
        """
        Check that the operation is valid (e.g., no division by zero).
        """
        operator = data.get('operator')
        operand2 = data.get('operand2')

        if operator == '/' and operand2 == 0:
            raise serializers.ValidationError("Division by zero is not allowed.")
        return data

    def create(self, validated_data):
        """
        Perform the calculation and store the result or any error.
        """
        operand1 = validated_data['operand1']
        operator = validated_data['operator']
        operand2 = validated_data['operand2']

        try:
            if operator == '+':
                result = operand1 + operand2
            elif operator == '-':
                result = operand1 - operand2
            elif operator == '*':
                result = operand1 * operand2
            elif operator == '/':
                result = operand1 / operand2
            else:
                raise serializers.ValidationError("Invalid operator.")

            validated_data['result'] = result
            validated_data['error'] = None
        except Exception as e:
            validated_data['result'] = None
            validated_data['error'] = str(e)

        return Calculation.objects.create(**validated_data)