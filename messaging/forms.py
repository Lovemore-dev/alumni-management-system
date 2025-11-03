from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()

class NewConversationForm(forms.Form):
    recipient = forms.ModelChoiceField(queryset=User.objects.none())
    content = forms.CharField(widget=forms.Textarea)

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        # exclude self from recipient list
        self.fields['recipient'].queryset = User.objects.exclude(id=user.id)
