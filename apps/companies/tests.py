from django.test import TestCase
from django.urls import reverse

from apps.common.factories import PASSWORD, make_job, make_recruiter

from .models import Company


class CompanyTests(TestCase):
    def test_public_company_page_lists_only_open_jobs(self):
        user, company = make_recruiter()
        make_job(company, user, title='Open job')
        make_job(company, user, title='Draft job', status='draft')
        response = self.client.get(reverse('companies:detail', args=[company.pk]))
        self.assertContains(response, 'Open job')
        self.assertNotContains(response, 'Draft job')

    def test_recruiter_can_edit_own_company(self):
        user, company = make_recruiter()
        self.client.login(username='recruiter@example.com', password=PASSWORD)
        response = self.client.post(reverse('companies:edit'), {'name': 'Renamed Corp', 'industry': 'IT'})
        self.assertRedirects(response, reverse('companies:edit'))
        company.refresh_from_db()
        self.assertEqual(company.name, 'Renamed Corp')

    def test_new_company_is_pending(self):
        self.assertEqual(Company.objects.create(name='X').verification_status, Company.Verification.PENDING)


from io import StringIO

from django.core.management import call_command


class DirectoryTests(TestCase):
    def setUp(self):
        self.it_user, self.it_company = make_recruiter(email='it@example.com', company_name='Techy Labs')
        self.it_company.sector = 'it'
        self.it_company.industry = 'Software'
        self.it_company.save()
        _, self.non_it = make_recruiter(email='non@example.com', company_name='Green Farms')
        self.non_it.sector = 'non_it'
        self.non_it.save()
        _, self.unclassified = make_recruiter(email='un@example.com', company_name='Mystery Traders')
        _, hidden = make_recruiter(email='h@example.com', company_name='Unverified IT', verified=False)
        hidden.sector = 'it'
        hidden.save()

    def test_it_section(self):
        response = self.client.get(reverse('companies:it'))
        self.assertContains(response, 'Techy Labs')
        for name in ('Green Farms', 'Mystery Traders', 'Unverified IT'):
            self.assertNotContains(response, name)

    def test_non_it_section_includes_unclassified_with_note(self):
        response = self.client.get(reverse('companies:non_it'))
        self.assertContains(response, 'Green Farms')
        self.assertContains(response, 'Mystery Traders')
        self.assertContains(response, 'Type not set yet')
        self.assertNotContains(response, 'Techy Labs')

    def test_open_job_count_and_redirect(self):
        make_job(self.it_company, self.it_user)
        make_job(self.it_company, self.it_user, title='Draft', status='draft')
        self.assertContains(self.client.get(reverse('companies:it')), '1 open job')
        self.assertRedirects(self.client.get(reverse('companies:list')), reverse('companies:it'))

    def test_search_and_detail_link(self):
        response = self.client.get(reverse('companies:it') + '?q=techy')
        self.assertContains(response, reverse('companies:detail', args=[self.it_company.pk]))
        self.assertNotContains(self.client.get(reverse('companies:it') + '?q=zzz'), 'Techy Labs')
        self.assertContains(self.client.get(reverse('companies:detail', args=[self.it_company.pk])), 'id="jobs"')

    def test_recruiter_can_set_sector(self):
        self.client.login(username='it@example.com', password=PASSWORD)
        self.client.post(reverse('companies:edit'), {'name': 'Techy Labs', 'sector': 'non_it'})
        self.it_company.refresh_from_db()
        self.assertEqual(self.it_company.sector, 'non_it')


class ClassifyCommandTests(TestCase):
    def test_dry_run_then_apply(self):
        _, software = make_recruiter(email='a@example.com', company_name='Soft Co')
        software.industry = 'Software development'
        software.save()
        _, farm = make_recruiter(email='b@example.com', company_name='Farm Co')
        farm.industry = 'Agriculture'
        farm.save()
        _, vague = make_recruiter(email='c@example.com', company_name='Vague Co')
        vague.industry = 'Misc'
        vague.save()
        call_command('classify_companies', stdout=StringIO())
        software.refresh_from_db()
        self.assertEqual(software.sector, '')  # dry run changes nothing
        call_command('classify_companies', '--apply', stdout=StringIO())
        for company in (software, farm, vague):
            company.refresh_from_db()
        self.assertEqual((software.sector, farm.sector, vague.sector), ('it', 'non_it', ''))
