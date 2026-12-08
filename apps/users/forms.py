"""Module for forms.py in the users package."""
from django import forms
from django.contrib.auth.models import User
from .models import UserProfile, DEPARTMENT_CHOICES

class RegisterForm(forms.ModelForm):
    full_name = forms.CharField(max_length=100)
    student_id = forms.CharField(max_length=20)
    department = forms.ChoiceField(choices=DEPARTMENT_CHOICES)
    year_of_study = forms.ChoiceField(choices=[(i, f'Year {i}') for i in range(1, 5)])
    profile_picture = forms.ImageField(required=False)
    password = forms.CharField(widget=forms.PasswordInput())
    confirm_password = forms.CharField(widget=forms.PasswordInput())

    class Meta:
        model = User
        fields = ['email']
        """Meta class."""

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already exists.")
        return email
        """Clean email."""

    def clean_student_id(self):
        student_id = self.cleaned_data.get('student_id')
        if UserProfile.objects.filter(student_id=student_id).exists():
            raise forms.ValidationError("Student ID already exists.")
        return student_id
        """Clean student id."""

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data
        """Clean."""
    """RegisterForm class."""
