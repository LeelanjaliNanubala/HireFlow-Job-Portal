import datetime

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import AuditLog, User
from apps.common.factories import PASSWORD, make_job, make_recruiter

from .models import Job
from .services import change_job_status, search_jobs
from apps.common.exceptions import ServiceError


class JobVisibilityTests(TestCase):
    def setUp(self):
        self.user, self.company = make_recruiter()

    def test_only_published_active_unexpired_verified_jobs_are_public(self):
        make_job(self.company, self.user, title='Visible')
        make_job(self.company, self.user, title='Draft', status='draft')
        make_job(self.company, self.user, title='Paused', status='paused')
        make_job(self.company, self.user, title='Closed', status='closed')
        make_job(self.company, self.user, title='Expired', deadline=datetime.date.today() - datetime.timedelta(days=1))
        make_job(self.company, self.user, title='Hidden', is_hidden_by_admin=True)
        _, pending = make_recruiter(email='p@example.com', company_name='Pending Co', verified=False)
        make_job(pending, None, title='Unverified company')
        titles = list(Job.objects.public().values_list('title', flat=True))
        self.assertEqual(titles, ['Visible'])

    def test_database_check_constraint_on_experience(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            make_job(self.company, self.user, experience_min=5, experience_max=1)

    def test_non_public_job_detail_is_404_for_visitors_but_preview_for_owner(self):
        job = make_job(self.company, self.user, status='draft')
        self.assertEqual(self.client.get(job.get_absolute_url()).status_code, 404)
        self.client.login(username='recruiter@example.com', password=PASSWORD)
        self.assertEqual(self.client.get(job.get_absolute_url()).status_code, 200)


class JobSearchTests(TestCase):
    def setUp(self):
        user, company = make_recruiter()
        make_job(company, user, title='Django Developer', location='Hyderabad', experience_min=0, experience_max=2)
        make_job(company, user, title='Data Analyst', location='Mumbai', employment_type='contract',
                 experience_min=3, experience_max=6, salary_max=900000)
        make_job(company, user, title='Python Intern', location='Hyderabad', employment_type='internship')

    def test_keyword_location_type_and_experience_filters(self):
        self.assertEqual(search_jobs({'q': 'django'}).count(), 1)
        self.assertEqual(search_jobs({'location': 'hyder'}).count(), 2)
        self.assertEqual(search_jobs({'employment_type': 'contract'}).count(), 1)
        self.assertEqual(search_jobs({'experience': '4'}).count(), 1)

    def test_sorting_by_title(self):
        titles = [job.title for job in search_jobs({'sort': 'title'})]
        self.assertEqual(titles, sorted(titles))

    def test_search_page_and_pagination(self):
        user, company = make_recruiter(email='r2@example.com', company_name='Big Co')
        for number in range(12):
            make_job(company, user, title=f'Role {number}')
        response = self.client.get(reverse('jobs:list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['page_obj']), 9)
        self.assertEqual(len(self.client.get(reverse('jobs:list') + '?page=2').context['page_obj']), 6)


class RecruiterJobManagementTests(TestCase):
    def setUp(self):
        self.user, self.company = make_recruiter()
        self.client.login(username='recruiter@example.com', password=PASSWORD)

    def _payload(self, **extra):
        data = {'title': 'Backend Engineer', 'description': 'Write APIs', 'location': 'Pune',
                'employment_type': 'full_time', 'experience_min': 1, 'experience_max': 4, 'salary_currency': 'INR',
                'deadline': (datetime.date.today() + datetime.timedelta(days=20)).isoformat(),
                'skills': 'Python, Django, python'}
        data.update(extra)
        return data

    def test_create_job_is_draft_with_unique_skills(self):
        response = self.client.post(reverse('jobs:create'), self._payload())
        self.assertRedirects(response, reverse('jobs:manage'))
        job = Job.objects.get(title='Backend Engineer')
        self.assertEqual(job.status, Job.Status.DRAFT)
        self.assertEqual(job.skills.count(), 2)

    def test_invalid_experience_range_and_past_deadline_rejected(self):
        self.client.post(reverse('jobs:create'), self._payload(experience_min=9, experience_max=2))
        self.client.post(reverse('jobs:create'), self._payload(deadline='2000-01-01'))
        self.assertEqual(Job.objects.count(), 0)

    def test_publish_pause_close_flow(self):
        job = make_job(self.company, self.user, status='draft')
        for target in ('published', 'paused', 'published', 'closed'):
            self.client.post(reverse('jobs:status', args=[job.pk]), {'status': target})
            job.refresh_from_db()
            self.assertEqual(job.status, target)

    def test_unverified_company_cannot_publish(self):
        user, company = make_recruiter(email='u@example.com', company_name='Unverified', verified=False)
        job = make_job(company, user, status='draft')
        with self.assertRaises(ServiceError):
            change_job_status(job, 'published')

    def test_cannot_edit_another_companys_job(self):
        other_user, other_company = make_recruiter(email='o@example.com', company_name='Other')
        job = make_job(other_company, other_user)
        self.assertEqual(self.client.get(reverse('jobs:edit', args=[job.pk])).status_code, 404)
        self.client.post(reverse('jobs:status', args=[job.pk]), {'status': 'closed'})
        job.refresh_from_db()
        self.assertEqual(job.status, Job.Status.PUBLISHED)


from types import SimpleNamespace

from apps.common.factories import make_admin, make_candidate
from .fraud import assess_job
from .models import JobReport


def _fake_job(description, **overrides):
    company = SimpleNamespace(website='https://acme.com', description='We build software', is_verified=True)
    data = dict(title='Role', description=description, responsibilities='', salary_max=1200000, salary_currency='INR',
                experience_max=3, company=company)
    data.update(overrides)
    return SimpleNamespace(**data)


class FraudIndicatorTests(TestCase):
    def test_clean_job_is_low(self):
        job = _fake_job('Build Django applications and REST APIs with a friendly team. You will write tests, review code '
                        'and deploy releases every week.')
        self.assertEqual(assess_job(job)['level'], 'low')

    def test_obvious_scam_is_high_with_reasons(self):
        job = _fake_job('Pay a registration fee of Rs 500. Send Aadhaar and bank account number on WhatsApp. Guaranteed '
                        'income! Mail hr.acme@gmail.com or http://bit.ly/xyz', salary_max=5000000, experience_max=0)
        result = assess_job(job)
        self.assertEqual(result['level'], 'high')
        codes = {item['code'] for item in result['indicators']}
        self.assertTrue({'payment', 'sensitive', 'short_links', 'free_email', 'messaging'} <= codes)

    def test_single_weak_indicator_is_not_high(self):
        job = _fake_job('Join our team. Apply by emailing careers@gmail.com. We will review your application and reply. '
                        'You will build and test web features with senior developers.')
        self.assertIn(assess_job(job)['level'], ('low', 'medium'))

    def test_unverified_company_and_short_text_add_indicators(self):
        job = _fake_job('Short text.', company=SimpleNamespace(website='', description='', is_verified=False))
        codes = {item['code'] for item in assess_job(job)['indicators']}
        self.assertTrue({'unverified', 'thin_company', 'vague'} <= codes)


class ReportJobTests(TestCase):
    def setUp(self):
        self.rec_user, self.company = make_recruiter()
        self.job = make_job(self.company, self.rec_user)
        make_candidate()
        make_admin()
        self.client.login(username='candidate@example.com', password=PASSWORD)

    def _report(self, job=None, category='registration_fee', details='They asked me to pay'):
        return self.client.post(reverse('jobs:report', args=[(job or self.job).pk]),
                                {'category': category, 'details': details})

    def test_candidate_can_report_and_job_stays_public(self):
        self._report()
        report = JobReport.objects.get()
        self.assertEqual((report.category, report.status), ('registration_fee', 'open'))
        self.assertTrue(Job.objects.public().filter(pk=self.job.pk).exists())  # nothing automatic happens
        self.assertContains(self.client.get(self.job.get_absolute_url()), 'You reported this job')

    def test_report_button_shown_with_categories(self):
        page = self.client.get(self.job.get_absolute_url())
        self.assertContains(page, 'Report this job')
        for label in ('Registration or other fee requested', 'Fake company information', 'Misleading salary',
                      'Suspicious contact details', 'Fraudulent job description', 'Other'):
            self.assertContains(page, label)

    def test_duplicate_and_invalid_reports_are_ignored(self):
        self._report()
        self._report()
        self._report(category='nonsense')
        self.assertEqual(JobReport.objects.count(), 1)

    def test_daily_limit(self):
        for number in range(5):
            JobReport.objects.create(job=make_job(self.company, self.rec_user, title=f'J{number}'),
                                     reporter=User.objects.get(email='candidate@example.com'), category='other')
        self._report()
        self.assertEqual(JobReport.objects.count(), 5)

    def test_only_candidates_can_report(self):
        self.client.logout()
        self.assertEqual(self._report().status_code, 302)  # login required
        self.client.login(username='recruiter@example.com', password=PASSWORD)
        self.assertEqual(self._report().status_code, 403)

    def test_cannot_report_non_public_job(self):
        draft = make_job(self.company, self.rec_user, title='Draft', status='draft')
        self.assertEqual(self._report(draft).status_code, 404)

    def test_admins_are_notified(self):
        self._report()
        self.assertTrue(User.objects.get(email='admin@example.com').notifications.filter(title='Job reported').exists())


class AdminReportReviewTests(TestCase):
    def setUp(self):
        self.rec_user, self.company = make_recruiter()
        self.job = make_job(self.company, self.rec_user)
        self.candidate, _ = make_candidate()
        make_admin()
        JobReport.objects.create(job=self.job, reporter=self.candidate, category='registration_fee', details='Fee asked')
        self.client.login(username='admin@example.com', password=PASSWORD)

    def test_review_pages_show_reports_and_indicators(self):
        page = self.client.get(reverse('analytics:admin_reports'))
        self.assertContains(page, 'Registration or other fee requested')
        self.assertContains(page, 'not proof of fraud')
        self.assertEqual(self.client.get(reverse('analytics:admin_reports') + '?tab=scan').status_code, 200)

    def _review(self, action):
        return self.client.post(reverse('analytics:admin_report_review', args=[self.job.pk]),
                                {'action': action, 'note': 'Checked'})

    def test_dismiss_keeps_job_public(self):
        self._review('dismiss')
        self.assertEqual(JobReport.objects.get().status, 'dismissed')
        self.assertTrue(Job.objects.public().filter(pk=self.job.pk).exists())
        self.assertTrue(self.candidate.notifications.filter(title='Your report was reviewed').exists())

    def test_hide_and_close_use_existing_moderation(self):
        self._review('hide')
        self.job.refresh_from_db()
        self.assertTrue(self.job.is_hidden_by_admin)
        self.assertEqual(JobReport.objects.get().status, 'actioned')
        self.assertTrue(AuditLog.objects.filter(action='job_report_hide').exists())
        job2 = make_job(self.company, self.rec_user, title='Second')
        JobReport.objects.create(job=job2, reporter=self.candidate, category='other')
        self.client.post(reverse('analytics:admin_report_review', args=[job2.pk]), {'action': 'close'})
        job2.refresh_from_db()
        self.assertEqual(job2.status, 'closed')

    def test_non_admin_forbidden(self):
        self.client.logout()
        self.client.login(username='candidate@example.com', password=PASSWORD)
        self.assertEqual(self._review('hide').status_code, 403)
        self.assertEqual(self.client.get(reverse('analytics:admin_reports')).status_code, 403)
