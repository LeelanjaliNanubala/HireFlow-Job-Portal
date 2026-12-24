from django import forms
from django.db.models import Q

from apps.common.forms import BootstrapFormMixin
from apps.jobs.models import Job

from .careers import TRACKS
from .models import CareerPreference


class AnalyzerForm(BootstrapFormMixin, forms.Form):
    resume = forms.ModelChoiceField(queryset=None, label='Your resume (PDF)', empty_label='Select a resume')
    job = forms.ModelChoiceField(queryset=None, required=False, label='Compare with a HireFlow job',
                                 empty_label='None - I will paste a job description')
    job_description = forms.CharField(required=False, max_length=8000, label='Or paste a job description',
                                      widget=forms.Textarea(attrs={'rows': 7, 'placeholder': 'Paste the job requirements here...'}))

    def __init__(self, *args, candidate, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['resume'].queryset = candidate.resumes.filter(file_type='pdf')
        public = Job.objects.public().values('pk')
        self.fields['job'].queryset = (Job.objects.filter(Q(pk__in=public) | Q(applications__candidate=candidate))
                                       .select_related('company').distinct().order_by('title'))
        self.fields['job'].label_from_instance = lambda job: f'{job.title} - {job.company.name}'
        self.fields['resume'].label_from_instance = lambda resume: resume.original_name

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get('job') and len((cleaned.get('job_description') or '').strip()) < 40:
            self.add_error('job_description', 'Choose a job above, or paste a job description (at least a few lines).')
        return cleaned


class CareerPreferenceForm(BootstrapFormMixin, forms.ModelForm):
    interests = forms.MultipleChoiceField(choices=TRACKS, required=False, widget=forms.CheckboxSelectMultiple,
                                          label='Areas that interest you')

    class Meta:
        model = CareerPreference
        fields = ['interests', 'preferred_roles', 'experience_level', 'projects']
        widgets = {'projects': forms.Textarea(attrs={'rows': 4, 'placeholder': 'One project per line, for example: '
                                                                                  'Student portal using Python and SQL'})}
        labels = {'preferred_roles': 'Roles you would like', 'experience_level': 'Your experience level',
                  'projects': 'Your projects (optional)'}
        help_texts = {'preferred_roles': 'For example: Data Analyst, QA Engineer'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['interests'].widget.attrs['class'] = 'form-check-input'
