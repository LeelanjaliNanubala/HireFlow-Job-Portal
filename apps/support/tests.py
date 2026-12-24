from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.common.factories import PASSWORD, make_admin, make_candidate

from .models import ContactMessage

GOOD = {'full_name': 'Asha Rao', 'email': 'asha@example.com', 'subject': 'Question about jobs',
        'message': 'How do I update my resume after applying?'}


class PageTests(TestCase):
    def test_public_pages_open(self):
        for name in ('support:about', 'support:help', 'support:contact'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_help_has_all_categories_and_footer_links(self):
        response = self.client.get(reverse('support:help'))
        for title in ('For candidates', 'For recruiters', 'Account and login', 'Job applications', 'Resumes',
                      'Notifications'):
            self.assertContains(response, title)
        self.assertContains(response, 'accordion-button')
        home = self.client.get(reverse('home'))
        for name in ('support:about', 'support:contact', 'support:help'):
            self.assertContains(home, reverse(name))


class ContactTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_valid_message_is_stored(self):
        response = self.client.post(reverse('support:contact'), GOOD)
        self.assertRedirects(response, reverse('support:contact'))
        self.assertEqual(ContactMessage.objects.get().subject, 'Question about jobs')

    def test_validation_errors(self):
        response = self.client.post(reverse('support:contact'), {**GOOD, 'email': 'bad', 'message': 'short'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_honeypot_stores_nothing(self):
        self.client.post(reverse('support:contact'), {**GOOD, 'website': 'http://spam.example.com'})
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_rate_limit(self):
        for _ in range(6):
            self.client.post(reverse('support:contact'), GOOD)
        self.assertEqual(ContactMessage.objects.count(), 5)

    @override_settings(EMAIL_NOTIFICATIONS_ENABLED=True, CONTACT_NOTIFY_EMAIL='team@example.com')
    def test_optional_email_to_admin(self):
        self.client.post(reverse('support:contact'), GOOD)
        self.assertEqual(mail.outbox[0].to, ['team@example.com'])

    def test_messages_visible_to_admin_only(self):
        ContactMessage.objects.create(**GOOD)
        make_candidate()
        self.client.login(username='candidate@example.com', password=PASSWORD)
        self.assertEqual(self.client.get(reverse('analytics:admin_messages')).status_code, 403)
        self.client.logout()
        make_admin()
        self.client.login(username='admin@example.com', password=PASSWORD)
        self.assertContains(self.client.get(reverse('analytics:admin_messages')), 'Question about jobs')
        self.client.post(reverse('analytics:admin_message_toggle', args=[ContactMessage.objects.get().pk]))
        self.assertTrue(ContactMessage.objects.get().is_handled)
