"""Module for forms.py in the clubs package."""
from django import forms
from .models import Club

class ClubForm(forms.ModelForm):
    """ClubForm class."""
    class Meta:
        """Meta class."""
        model = Club
        fields = ['name', 'description', 'short_description', 'logo', 'banner_image', 'category', 'max_members']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'short_description': forms.Textarea(attrs={'rows': 2}),
        }
        """Meta class."""
    """ClubForm class."""
