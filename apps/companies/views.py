from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.accounts.permissions import recruiter_required
from apps.jobs.models import Job

from .forms import CompanyForm
from .models import Company


def company_detail(request, pk):
    """Public company profile with its open jobs."""
    company = get_object_or_404(Company, pk=pk)
    jobs = Job.objects.public().filter(company=company).prefetch_related('job_skills__skill')
    return render(request, 'public/company_detail.html', {'company': company, 'jobs': jobs})


@recruiter_required
def company_edit(request):
    """Recruiter edits their own company profile."""
    company = request.company
    form = CompanyForm(request.POST or None, instance=company)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Company profile updated.')
        return redirect('companies:edit')
    return render(request, 'recruiter/company_form.html', {'form': form, 'company': company})


def company_list(request):
    return redirect('companies:it')


def _directory(request, sector):
    """Verified companies of one section (IT or Non-IT) with their number of open jobs."""
    open_jobs = Q(jobs__status=Job.Status.PUBLISHED, jobs__is_hidden_by_admin=False,
                  jobs__deadline__gte=timezone.localdate())
    verified = Company.objects.filter(verification_status=Company.Verification.VERIFIED)
    it_filter = Q(sector=Company.Sector.IT)
    non_it_filter = Q(sector=Company.Sector.NON_IT) | Q(sector='')  # not classified yet -> Non-IT, with a note
    qs = verified.filter(it_filter if sector == 'it' else non_it_filter)
    query = request.GET.get('q', '').strip()
    if query:
        qs = qs.filter(Q(name__icontains=query) | Q(industry__icontains=query))
    qs = qs.annotate(open_job_count=Count('jobs', filter=open_jobs, distinct=True)).order_by('name')
    page_obj = Paginator(qs, 12).get_page(request.GET.get('page'))
    return render(request, 'public/company_list.html', {
        'page_obj': page_obj, 'sector': sector, 'q': query,
        'it_total': verified.filter(it_filter).count(), 'non_it_total': verified.filter(non_it_filter).count(),
    })


def it_companies(request):
    return _directory(request, 'it')


def non_it_companies(request):
    return _directory(request, 'non_it')
