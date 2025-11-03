from django import forms
from accounts.models import CustomUser
from .models import UserProfile

class UserProfile(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["photo", "bio", "phone_number", "is_alumni","graduation_year"]

class CustomUserUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
