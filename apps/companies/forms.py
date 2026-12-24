from django import forms

from apps.common.forms import BootstrapFormMixin

from .models import Company


class CompanyForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name', 'sector', 'industry', 'size', 'location', 'website', 'description']
        widgets = {'description': forms.Textarea(attrs={'rows': 5})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sector'].choices = [('', 'Select IT or Non-IT')] + list(Company.Sector.choices)
        self.fields['sector'].label = 'Company type'
        self.fields['sector'].help_text = 'Decides whether the company appears under IT or Non-IT companies.'
