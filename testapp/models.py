from django.db import models
from django.contrib.auth.models import User

class Calculation(models.Model):
    operand1 = models.FloatField()
    operator = models.CharField(max_length=1)
    operand2 = models.FloatField()
    result = models.FloatField(blank=True, null=True)
    error = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.operand1} {self.operator} {self.operand2} = {self.result}"