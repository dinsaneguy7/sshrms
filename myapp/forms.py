from django import forms
from .models import Employee, Department

class DepartmentForm(forms.ModelForm):
    """Form to Create/Update Departments."""
    class Meta:
        model = Department
        fields = '__all__'

class EmployeeForm(forms.ModelForm):
    """
    Form to Create/Update Employee records.
    Uses 'date' input type for the date_joined field for a better UI experience.
    """
    class Meta:
        model = Employee
        fields = '__all__'
        widgets = {
            'date_joined': forms.DateInput(attrs={'type': 'date'}),
        }
