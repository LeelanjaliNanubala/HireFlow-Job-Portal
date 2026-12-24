import io

from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from apps.candidates.models import CandidateSkill, Resume
from apps.candidates.services import get_or_create_skill
from apps.common.factories import (PASSWORD, SAMPLE_RESUME_TEXT, TEST_MEDIA_ROOT, make_candidate, make_job,
                                   make_recruiter, make_resume, make_text_pdf)
from apps.jobs.services import set_job_skills

from . import careers, matching
from .models import CareerPreference, ResumeAnalysis
from .pdf import extract_pdf_text
from .skills import extract_skills, jd_keywords, skill_present


class SkillAndMatchingTests(SimpleTestCase):
    def test_skill_detection_uses_whole_words(self):
        self.assertEqual(extract_skills('I know MySQL only'), ['MySQL'])           # not "SQL"
        self.assertNotIn('Java', extract_skills('javascript developer'))
        self.assertNotIn('Excel', extract_skills('excellent communication'))
        self.assertIn('JavaScript', extract_skills('JS and node.js'))
        self.assertNotIn('R', extract_skills('R&D and ROI'))
        self.assertTrue(skill_present('works with REST APIs', 'REST API'))

    def test_example_from_the_brief(self):
        result = matching.analyze(SAMPLE_RESUME_TEXT, ['Python', 'Django', 'SQL', 'REST API', 'Git'],
                                  job_text='Python developer building REST API services with Django.')
        self.assertEqual(result['matched'], ['Python', 'SQL', 'Git'])
        self.assertEqual(result['missing'], ['Django', 'REST API'])
        self.assertGreater(result['score'], 0)
        self.assertLess(result['score'], 100)
        self.assertEqual({c['key'] for c in result['components']}, {'skills', 'keywords', 'structure'})
        self.assertTrue(any('Django' in tip for tip in result['suggestions']))

    def test_score_never_invents_skills(self):
        result = matching.analyze('Just a short note.', ['Python', 'SQL'])
        self.assertEqual(result['matched'], [])
        self.assertEqual(result['parsed']['skills'], [])

    def test_keywords_exclude_skills(self):
        words = jd_keywords('Python Python reporting reporting dashboards stakeholders', exclude_skills=['Python'])
        self.assertIn('reporting', words)
        self.assertNotIn('python', words)

    def test_pdf_reading_statuses(self):
        self.assertEqual(extract_pdf_text(io.BytesIO(make_text_pdf(SAMPLE_RESUME_TEXT))).status, 'ok')
        self.assertEqual(extract_pdf_text(io.BytesIO(make_text_pdf(''))).status, 'scanned')
        self.assertEqual(extract_pdf_text(io.BytesIO(b'not a pdf')).status, 'unreadable')

    def test_career_example_data_analytics(self):
        recs = careers.recommend(['Python', 'SQL', 'Excel'], interests=['data'], preferred_text='Data analyst')
        self.assertEqual(recs[0]['role']['title'], 'Junior Data Analyst')
        self.assertEqual(recs[0]['missing_required'], [])
        titles = [item['role']['title'] for item in recs]
        self.assertIn('Reporting Analyst', titles)

    def test_every_role_uses_catalogue_skills(self):
        from .skills import SKILL_CATALOG
        for role in careers.ROLES:
            for name in role['required'] + role['nice']:
                self.assertIn(name, SKILL_CATALOG, role['title'])

    def test_career_needs_some_input(self):
        self.assertEqual(careers.recommend([], [], ''), [])


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class AnalyzerViewTests(TestCase):
    def setUp(self):
        self.rec_user, self.company = make_recruiter()
        self.job = make_job(self.company, self.rec_user, title='Python Developer')
        set_job_skills(self.job, ['Python', 'Django', 'SQL', 'REST API', 'Git'])
        self.user, self.profile = make_candidate()
        self.resume = make_resume(self.profile, 'cv.pdf', make_text_pdf(SAMPLE_RESUME_TEXT))
        self.client.login(username='candidate@example.com', password=PASSWORD)

    def test_analyze_against_job_and_view_report(self):
        response = self.client.post(reverse('insights:analyzer'), {'resume': self.resume.pk, 'job': self.job.pk})
        analysis = ResumeAnalysis.objects.get()
        self.assertRedirects(response, reverse('insights:analysis_detail', args=[analysis.pk]))
        self.assertEqual(analysis.result['matched'], ['Python', 'SQL', 'Git'])
        page = self.client.get(reverse('insights:analysis_detail', args=[analysis.pk]))
        self.assertContains(page, 'Django')
        self.assertContains(page, 'does not guarantee')
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.text_status, 'ok')

    def test_original_resume_is_untouched(self):
        before = open(self.resume.file.path, 'rb').read()
        self.client.post(reverse('insights:analyzer'), {'resume': self.resume.pk, 'job': self.job.pk})
        self.assertEqual(open(self.resume.file.path, 'rb').read(), before)

    def test_pasted_description_and_different_jobs(self):
        self.client.post(reverse('insights:analyzer'), {
            'resume': self.resume.pk, 'job_description': 'We need Python, SQL and Excel skills for reporting work.'})
        self.client.post(reverse('insights:analyzer'), {'resume': self.resume.pk, 'job': self.job.pk})
        self.assertEqual(ResumeAnalysis.objects.count(), 2)

    def test_needs_job_or_description(self):
        response = self.client.post(reverse('insights:analyzer'), {'resume': self.resume.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ResumeAnalysis.objects.count(), 0)

    def test_scanned_pdf_explains_ocr_limit(self):
        scanned = make_resume(self.profile, 'scan.pdf', make_text_pdf(''))
        response = self.client.post(reverse('insights:analyzer'), {'resume': scanned.pk, 'job': self.job.pk})
        self.assertContains(response, 'OCR')
        self.assertEqual(ResumeAnalysis.objects.count(), 0)

    def test_other_candidates_cannot_see_or_delete_analysis(self):
        self.client.post(reverse('insights:analyzer'), {'resume': self.resume.pk, 'job': self.job.pk})
        analysis = ResumeAnalysis.objects.get()
        make_candidate(email='other@example.com')
        self.client.logout()
        self.client.login(username='other@example.com', password=PASSWORD)
        self.assertEqual(self.client.get(reverse('insights:analysis_detail', args=[analysis.pk])).status_code, 404)
        self.client.post(reverse('insights:analysis_delete', args=[analysis.pk]))
        self.assertEqual(ResumeAnalysis.objects.count(), 1)

    def test_cannot_use_someone_elses_resume(self):
        _, other_profile = make_candidate(email='other@example.com')
        other_resume = make_resume(other_profile, 'o.pdf', make_text_pdf(SAMPLE_RESUME_TEXT))
        self.client.post(reverse('insights:analyzer'), {'resume': other_resume.pk, 'job': self.job.pk})
        self.assertEqual(ResumeAnalysis.objects.count(), 0)

    def test_recruiter_cannot_use_analyzer_and_delete_works_for_owner(self):
        self.client.post(reverse('insights:analyzer'), {'resume': self.resume.pk, 'job': self.job.pk})
        analysis = ResumeAnalysis.objects.get()
        self.client.post(reverse('insights:analysis_delete', args=[analysis.pk]))
        self.assertEqual(ResumeAnalysis.objects.count(), 0)
        self.client.logout()
        self.client.login(username='recruiter@example.com', password=PASSWORD)
        self.assertEqual(self.client.get(reverse('insights:analyzer')).status_code, 403)

    def test_docx_resumes_are_not_offered(self):
        Resume.objects.create(candidate=self.profile, file_type='docx', original_name='x.docx', file_size=1,
                              file='resumes/x.docx')
        page = self.client.get(reverse('insights:analyzer'))
        self.assertNotContains(page, 'x.docx')


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class CareerViewTests(TestCase):
    def setUp(self):
        self.user, self.profile = make_candidate()
        self.client.login(username='candidate@example.com', password=PASSWORD)

    def test_empty_state(self):
        self.assertContains(self.client.get(reverse('insights:career')), 'Tell us about yourself')

    def test_recommendations_from_profile_and_interests(self):
        for name in ('Python', 'SQL', 'Excel'):
            CandidateSkill.objects.create(candidate=self.profile, skill=get_or_create_skill(name))
        self.client.post(reverse('insights:career_preferences'), {
            'interests': ['data'], 'preferred_roles': 'Data analyst', 'experience_level': 'fresher',
            'projects': 'Sales dashboard in Excel'})
        self.assertEqual(CareerPreference.objects.get().interests, ['data'])
        user, company = make_recruiter()
        make_job(company, user, title='Junior Data Analyst')
        page = self.client.get(reverse('insights:career'))
        self.assertContains(page, 'Junior Data Analyst')
        self.assertContains(page, 'does not promise a job')
        top_two = page.context['recommendations'][:2]
        self.assertIn('Junior Data Analyst', [item['role']['title'] for item in top_two])
        analyst = next(item for item in top_two if item['role']['title'] == 'Junior Data Analyst')
        self.assertTrue(analyst['jobs'])

    def test_preferences_can_be_updated(self):
        self.client.post(reverse('insights:career_preferences'), {'interests': ['web'], 'experience_level': 'fresher'})
        self.client.post(reverse('insights:career_preferences'), {'interests': ['testing', 'cloud'], 'experience_level': '1_to_3'})
        preference = CareerPreference.objects.get()
        self.assertEqual(preference.interests, ['testing', 'cloud'])
        self.assertEqual(preference.experience_level, '1_to_3')

    def test_projects_text_adds_skills_but_nothing_is_invented(self):
        self.client.post(reverse('insights:career_preferences'), {'interests': [], 'experience_level': 'fresher',
                                                                   'projects': 'Built a site with Django and Git'})
        page = self.client.get(reverse('insights:career'))
        self.assertEqual(sorted(page.context['sources']['all']), ['Django', 'Git'])
