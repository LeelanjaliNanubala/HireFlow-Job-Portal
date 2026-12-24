from django.test import TestCase
from django.urls import reverse

from apps.common.factories import PASSWORD, make_admin, make_candidate, make_recruiter

from .models import User


class UserModelTests(TestCase):
    def test_password_is_hashed_and_email_is_lowercased(self):
        user = User.objects.create_user(email='Mixed@Example.COM', password=PASSWORD, full_name='A')
        self.assertEqual(user.email, 'mixed@example.com')
        self.assertNotEqual(user.password, PASSWORD)
        self.assertTrue(user.check_password(PASSWORD))

    def test_superuser_gets_admin_role(self):
        self.assertEqual(make_admin().role, User.Role.ADMIN)


class RegistrationTests(TestCase):
    def test_candidate_registration_creates_profile_and_logs_in(self):
        response = self.client.post(reverse('accounts:register_candidate'), {
            'full_name': 'Asha Rao', 'email': 'asha@example.com', 'phone': '999',
            'password1': PASSWORD, 'password2': PASSWORD})
        self.assertRedirects(response, reverse('candidates:profile'))
        user = User.objects.get(email='asha@example.com')
        self.assertEqual(user.role, User.Role.CANDIDATE)
        self.assertTrue(hasattr(user, 'candidate_profile'))

    def test_recruiter_registration_creates_pending_company(self):
        self.client.post(reverse('accounts:register_recruiter'), {
            'full_name': 'Ravi', 'email': 'ravi@example.com', 'company_name': 'NewCo', 'designation': 'HR',
            'password1': PASSWORD, 'password2': PASSWORD})
        user = User.objects.get(email='ravi@example.com')
        self.assertEqual(user.role, User.Role.RECRUITER)
        self.assertEqual(user.recruiter_profile.company.name, 'NewCo')
        self.assertFalse(user.recruiter_profile.company.is_verified)

    def test_duplicate_email_and_password_mismatch_rejected(self):
        make_candidate(email='dup@example.com')
        response = self.client.post(reverse('accounts:register_candidate'), {
            'full_name': 'X', 'email': 'DUP@example.com', 'password1': PASSWORD, 'password2': 'different'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.filter(email__iexact='dup@example.com').count(), 1)


class LoginAndRoleTests(TestCase):
    def test_login_redirects_by_role(self):
        make_candidate()
        make_recruiter()
        make_admin()
        expectations = {
            'candidate@example.com': reverse('candidates:dashboard'),
            'recruiter@example.com': reverse('analytics:recruiter_dashboard'),
            'admin@example.com': reverse('analytics:admin_dashboard'),
        }
        for email, target in expectations.items():
            response = self.client.post(reverse('accounts:login'), {'username': email, 'password': PASSWORD})
            self.assertRedirects(response, reverse('accounts:dashboard'), fetch_redirect_response=False)
            self.assertRedirects(self.client.get(reverse('accounts:dashboard')), target,
                                 fetch_redirect_response=False)
            self.client.post(reverse('accounts:logout'))

    def test_wrong_password_fails(self):
        make_candidate()
        response = self.client.post(reverse('accounts:login'),
                                    {'username': 'candidate@example.com', 'password': 'nope'})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_role_pages_are_protected(self):
        make_candidate()
        self.client.login(username='candidate@example.com', password=PASSWORD)
        self.assertEqual(self.client.get(reverse('analytics:admin_dashboard')).status_code, 403)
        self.assertEqual(self.client.get(reverse('jobs:manage')).status_code, 403)

    def test_anonymous_is_sent_to_login(self):
        response = self.client.get(reverse('candidates:dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('accounts:login'), response.url)

    def test_logout_requires_post(self):
        make_candidate()
        self.client.login(username='candidate@example.com', password=PASSWORD)
        self.assertEqual(self.client.get(reverse('accounts:logout')).status_code, 405)


class PasswordResetTests(TestCase):
    def test_reset_email_is_sent(self):
        from django.core import mail
        make_candidate()
        response = self.client.post(reverse('accounts:password_reset'), {'email': 'candidate@example.com'})
        self.assertRedirects(response, reverse('accounts:password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)


import re

from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings

from apps.common.factories import TEST_MEDIA_ROOT, make_png_bytes


class PasswordToggleTests(TestCase):
    def test_password_fields_have_show_hide_button(self):
        for name in ('accounts:login', 'accounts:register_candidate', 'accounts:register_recruiter'):
            self.assertContains(self.client.get(reverse(name)), 'hf-toggle-password')

    def test_email_only_form_has_no_toggle(self):
        self.assertNotContains(self.client.get(reverse('accounts:password_reset')), 'hf-toggle-password')


class ForgotPasswordTests(TestCase):
    def test_login_page_links_to_forgot_password(self):
        self.assertContains(self.client.get(reverse('accounts:login')), reverse('accounts:password_reset'))

    def test_unknown_email_gets_same_answer_and_no_email(self):
        response = self.client.post(reverse('accounts:password_reset'), {'email': 'nobody@example.com'})
        self.assertRedirects(response, reverse('accounts:password_reset_done'))
        self.assertEqual(len(mail.outbox), 0)

    def test_full_reset_flow(self):
        make_candidate()
        self.client.post(reverse('accounts:password_reset'), {'email': 'candidate@example.com'})
        link = re.search(r'http://testserver(/accounts/reset/\S+)', mail.outbox[0].body).group(1)
        response = self.client.get(link, follow=True)
        self.assertContains(response, 'Choose a new password')
        set_url = response.redirect_chain[-1][0]
        done = self.client.post(set_url, {'new_password1': 'Another-Strong-1!', 'new_password2': 'Another-Strong-1!'})
        self.assertRedirects(done, reverse('accounts:password_reset_complete'))
        self.assertTrue(self.client.login(username='candidate@example.com', password='Another-Strong-1!'))

    def test_invalid_or_expired_link_shows_message(self):
        response = self.client.get('/accounts/reset/MQ/not-a-valid-token/', follow=True)
        self.assertContains(response, 'Link expired')


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class ProfilePictureTests(TestCase):
    def setUp(self):
        self.candidate, _ = make_candidate()
        self.client.login(username='candidate@example.com', password=PASSWORD)

    def _upload(self, name='me.png', content=None, content_type='image/png'):
        upload = SimpleUploadedFile(name, content if content is not None else make_png_bytes(), content_type=content_type)
        return self.client.post(reverse('accounts:picture_update'), {'picture': upload})

    def test_upload_is_cleaned_and_shown(self):
        self._upload()
        self.candidate.refresh_from_db()
        self.assertTrue(self.candidate.profile_picture)
        response = self.client.get(reverse('accounts:avatar', args=[self.candidate.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(b''.join(response.streaming_content).startswith(b'\xff\xd8'))  # JPEG
        self.assertContains(self.client.get(reverse('candidates:dashboard')), 'hf-avatar-img')

    def test_default_avatar_without_picture(self):
        self.assertContains(self.client.get(reverse('candidates:dashboard')), 'hf-avatar-default')

    def test_invalid_file_rejected(self):
        self._upload(name='fake.png', content=b'this is not an image')
        self.candidate.refresh_from_db()
        self.assertFalse(self.candidate.profile_picture)

    @override_settings(MAX_PROFILE_PICTURE_MB=0)
    def test_too_large_rejected(self):
        self._upload()
        self.candidate.refresh_from_db()
        self.assertFalse(self.candidate.profile_picture)

    def test_replace_and_remove_delete_old_files(self):
        self._upload()
        self.candidate.refresh_from_db()
        first = self.candidate.profile_picture.name
        storage = self.candidate._meta.get_field('profile_picture').storage
        self._upload()
        self.candidate.refresh_from_db()
        self.assertNotEqual(first, self.candidate.profile_picture.name)
        self.assertFalse(storage.exists(first))
        second = self.candidate.profile_picture.name
        self.client.post(reverse('accounts:picture_remove'))
        self.candidate.refresh_from_db()
        self.assertFalse(self.candidate.profile_picture)
        self.assertFalse(storage.exists(second))

    def test_other_users_cannot_view_but_admin_can(self):
        self._upload()
        make_candidate(email='other@example.com')
        make_admin()
        url = reverse('accounts:avatar', args=[self.candidate.pk])
        self.client.logout()
        self.assertEqual(self.client.get(url).status_code, 302)  # login required
        self.client.login(username='other@example.com', password=PASSWORD)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.logout()
        self.client.login(username='admin@example.com', password=PASSWORD)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_upload_only_changes_own_picture(self):
        other, _ = make_candidate(email='other@example.com')
        self._upload()
        other.refresh_from_db()
        self.assertFalse(other.profile_picture)

    def test_recruiter_can_upload_admin_cannot(self):
        make_recruiter()
        make_admin()
        self.client.logout()
        self.client.login(username='recruiter@example.com', password=PASSWORD)
        self._upload()
        self.assertTrue(User.objects.get(email='recruiter@example.com').profile_picture)
        self.assertContains(self.client.get(reverse('accounts:profile')), 'Profile picture')
        self.client.logout()
        self.client.login(username='admin@example.com', password=PASSWORD)
        self.assertEqual(self._upload().status_code, 403)

    def test_picture_pages_require_post_and_login(self):
        self.assertEqual(self.client.get(reverse('accounts:picture_update')).status_code, 405)
        self.client.logout()
        self.assertEqual(self.client.post(reverse('accounts:picture_update')).status_code, 302)
