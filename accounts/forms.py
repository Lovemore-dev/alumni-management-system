from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser, AlumnusProfile, StudentProfile, JobApplication, Job

# class CustomUserCreationForm(UserCreationForm):
#     class Meta(UserCreationForm.Meta):
#         model = CustomUser
#         fields = ('username', 'email', 'role')

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('first_name', 'last_name', 'username', 'email', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for visible in self.visible_fields():
            if visible.name == "role":
                css_class = "form-select"
            else:
                css_class = "form-control"
            visible.field.widget.attrs["class"] = css_class

    def save(self, commit=True):
        user = super().save(commit=False)
        #Auto-capitalize first and last names
        user.first_name = self.cleaned_data['first_name'].title()
        user.last_name = self.cleaned_data['last_name'].title()
        if commit:
            user.save()
        return user

class CustomUserUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

class AlumnusProfileForm(forms.ModelForm):
    class Meta:
        model = AlumnusProfile
        fields = [
            'graduation_year', 
            'program',
            'profile_image',
        ]
        widgets = {
            'graduation_year': forms.NumberInput(attrs={'min': 1900, 'max': 2100}),
        }

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = [
            'enrollment_year', 
            'program',
            'profile_image',
        ]
        widgets = {
            'enrollment_year': forms.NumberInput(attrs={'min': 1900, 'max': 2100}),
        }

class CustomAuthenticationForm(AuthenticationForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'password')

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            'title',
            'description',
            'company',
            'location',
            'status',
            'job_type',       
            'external_url',   
            'application_deadline',
            'category'
            ]
        
        widgets = {
            'title': forms.TextInput(attrs={'class': 'vTextField'}),
            'description': forms.Textarea(attrs={'class': 'vLargeTextField'}),
            'company': forms.TextInput(attrs={'class': 'vTextField'}),
            'location': forms.TextInput(attrs={'class': 'vTextField'}),
            'status': forms.Select(attrs={'class': 'vSelect'}),
            'job_type': forms.Select(attrs={'class': 'vSelect'}),
            'external_url': forms.URLInput(attrs={'class': 'vURLField'}),
            'application_deadline': forms.DateInput(attrs={'class': 'vDateField', 'type': 'date'}),
            'category': forms.Select(attrs={'class': 'vSelect'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        job_type = cleaned_data.get('job_type')
        external_url = cleaned_data.get('external_url')

        if job_type == Job.EXTERNAL and not external_url:
            self.add_error('external_url', 'This field is required for external jobs.')
        return cleaned_data

class JobApplicationForm(forms.ModelForm):
    phone_number = forms.CharField(max_length=20, required=True)
    linkedin_url = forms.URLField(required=False)
    availability_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    supporting_document = forms.FileField(  # ✅ single file now
        required=False
    )

    class Meta:
        model = JobApplication
        fields = [
            'resume',
            'cover_letter',
            'phone_number',
            'linkedin_url',
            'availability_date',
            'supporting_document'
        ]
        widgets = {
            'cover_letter': forms.Textarea(attrs={'rows': 5}),
        }



