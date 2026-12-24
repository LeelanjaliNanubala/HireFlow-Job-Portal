from django import forms

from apps.common.forms import BootstrapFormMixin

from .models import ContactMessage


class ContactForm(BootstrapFormMixin, forms.ModelForm):
    # Honeypot: real visitors never see or fill this field, simple spam bots often do.
    website = forms.CharField(required=False, label='Leave this empty',
                              widget=forms.TextInput(attrs={'tabindex': '-1', 'autocomplete': 'off'}))

    class Meta:
        model = ContactMessage
        fields = ['full_name', 'email', 'subject', 'message']
        widgets = {'message': forms.Textarea(attrs={'rows': 6})}

    def clean_full_name(self):
        value = ' '.join(self.cleaned_data['full_name'].split())
        if len(value) < 2:
            raise forms.ValidationError('Please enter your full name.')
        return value

    def clean_subject(self):
        value = ' '.join(self.cleaned_data['subject'].split())
        if len(value) < 3:
            raise forms.ValidationError('Please enter a subject (at least 3 characters).')
        return value

    def clean_message(self):
        value = self.cleaned_data['message'].strip()
        if len(value) < 10:
            raise forms.ValidationError('Please write a message of at least 10 characters.')
        return value
