from django import forms
from .models import Event

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            'title',
            'description',
            'start_time',
            'end_time',
            'location',
            'is_online',
            'meeting_link',
            'capacity',
            'event_type',
            'banner',
            'is_paid',
            'ticket_price',
            'payment_deadline',
            'ticket_template',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'payment_deadline': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            # Apply Bootstrap styling
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.FileInput):
                field.widget.attrs['class'] = 'form-control'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'

        # Add placeholders for clarity
        self.fields['title'].widget.attrs['placeholder'] = "Enter event title"
        self.fields['location'].widget.attrs['placeholder'] = "Enter event location"
        self.fields['meeting_link'].widget.attrs['placeholder'] = "Paste meeting link if online"
        self.fields['capacity'].widget.attrs['placeholder'] = "Maximum attendees"
        self.fields['ticket_price'].widget.attrs['placeholder'] = "Enter price if paid"
        self.fields['start_time'].widget.attrs['placeholder'] = "YYYY-MM-DD HH:MM"
        self.fields['end_time'].widget.attrs['placeholder'] = "YYYY-MM-DD HH:MM"
        self.fields['payment_deadline'].widget.attrs['placeholder'] = "Deadline for ticket sales"

class PhoneNumberForm(forms.Form):
    phone_number = forms.CharField(
        label="Mobile Money Number",
        max_length=15,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. 2567XXXXXXXX'})
    )