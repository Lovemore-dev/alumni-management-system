from django import forms
from .models import MentorProfile, ExpertiseArea, MentorRequest

class MentorProfileForm(forms.ModelForm):
    expertise = forms.ModelMultipleChoiceField(
        queryset=ExpertiseArea.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False
    )

    # Extra field for new expertise
    new_expertise = forms.CharField(
        required=False,
        label="Add New Expertise",
        help_text="If your expertise area is not listed, add it here."
    )

    class Meta:
        model = MentorProfile
        fields = ['bio', 'expertise', 'new_expertise', 'available']

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
            self.save_m2m()

            # Handle new expertise
            new_exp = self.cleaned_data.get("new_expertise")
            if new_exp:
                exp_obj, created = ExpertiseArea.objects.get_or_create(name=new_exp.strip())
                instance.expertise.add(exp_obj)

        return instance


class MentorRequestForm(forms.ModelForm):
    class Meta:
        model = MentorRequest
        fields = []
