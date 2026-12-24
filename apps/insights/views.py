"""Candidate pages: resume analyzer and career guidance."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.permissions import candidate_required
from apps.candidates.services import get_profile
from apps.common.exceptions import ServiceError

from .forms import AnalyzerForm, CareerPreferenceForm
from .models import CareerPreference, ResumeAnalysis
from .resume_parser import SECTION_LABELS, SECTION_ORDER
from .services import analyze_for_candidate, career_guidance


@candidate_required
def analyzer(request):
    profile = get_profile(request.user)
    initial = {}
    if request.GET.get('job', '').isdigit():
        initial['job'] = int(request.GET['job'])
    default_resume = profile.resumes.filter(file_type='pdf', is_default=True).first()
    if default_resume:
        initial['resume'] = default_resume.pk
    form = AnalyzerForm(request.POST or None, candidate=profile, initial=initial)
    if request.method == 'POST' and form.is_valid():
        try:
            analysis = analyze_for_candidate(profile, form.cleaned_data['resume'], form.cleaned_data['job'],
                                             form.cleaned_data['job_description'])
        except ServiceError as error:
            form.add_error(None, error.message)
        else:
            return redirect('insights:analysis_detail', pk=analysis.pk)
    return render(request, 'candidate/analyzer.html', {
        'form': form,
        'pdf_count': profile.resumes.filter(file_type='pdf').count(),
        'recent': profile.resume_analyses.all()[:5],
    })


@candidate_required
def analysis_list(request):
    profile = get_profile(request.user)
    return render(request, 'candidate/analysis_list.html', {'items': profile.resume_analyses.select_related('resume')})


@candidate_required
def analysis_detail(request, pk):
    analysis = get_object_or_404(ResumeAnalysis.objects.select_related('resume', 'job'), pk=pk,
                                 candidate=get_profile(request.user))  # only your own analyses
    sections = [(SECTION_LABELS[key], analysis.result['parsed']['sections'][key]) for key in SECTION_ORDER]
    return render(request, 'candidate/analysis_detail.html', {'analysis': analysis, 'result': analysis.result,
                                                              'sections': sections})


@candidate_required
@require_POST
def analysis_delete(request, pk):
    get_object_or_404(ResumeAnalysis, pk=pk, candidate=get_profile(request.user)).delete()
    messages.success(request, 'Analysis deleted.')
    return redirect('insights:analysis_list')


@candidate_required
def career(request):
    profile = get_profile(request.user)
    preference = CareerPreference.objects.filter(candidate=profile).first()
    context = career_guidance(profile, preference)
    education = list(profile.educations.all()[:3])
    return render(request, 'candidate/career.html', {'preference': preference, 'education': education,
                                                     'profile': profile, **context})


@candidate_required
def career_preferences(request):
    profile = get_profile(request.user)
    preference = CareerPreference.objects.filter(candidate=profile).first()
    form = CareerPreferenceForm(request.POST or None, instance=preference)
    if request.method == 'POST' and form.is_valid():
        saved = form.save(commit=False)
        saved.candidate = profile
        saved.save()
        messages.success(request, 'Your career preferences were saved.')
        return redirect('insights:career')
    return render(request, 'candidate/career_preferences.html', {'form': form})
