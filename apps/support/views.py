"""About Us, Help Center and Contact Us."""
import hashlib

from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.core.mail import send_mail
from django.shortcuts import redirect, render

from .forms import ContactForm

CONTACT_LIMIT = 5            # messages per visitor ...
CONTACT_WINDOW_SECONDS = 3600  # ... per hour


def about(request):
    return render(request, 'support/about.html')


FAQS = {
    'candidate_faqs': [
        ('How do I create a candidate account?', 'Click Sign up, choose "I\'m looking for a job", fill in your details and then complete your profile (education, experience, skills).'),
        ('How do I find jobs?', 'Open Find jobs. Search by keyword, location, employment type and experience, and sort by newest, closing date or salary.'),
        ('Can I save a job for later?', 'Yes. Press Save job on a job page. Your saved jobs are listed under Saved in the menu.'),
        ('How do I know which roles suit me?', 'Use Career Guidance (candidate menu). Choose your interests and skills and HireFlow suggests entry-level roles, skill gaps and a learning roadmap. It is guidance, not a promise of a job.'),
    ],
    'recruiter_faqs': [
        ('How do I start hiring?', 'Register as a recruiter, complete your company profile and wait for an administrator to verify the company. Then create a job and press Publish.'),
        ('Why can\'t I publish my job?', 'Jobs can only be published by verified companies and need a deadline in the future. Check your company status on the dashboard.'),
        ('How do I review many applicants quickly?', 'Open a job\'s applicants and choose Smart view. It compares each applicant\'s skills with the job\'s required skills and explains the result. You still decide who to shortlist or reject.'),
        ('How do I schedule an interview?', 'Shortlist the candidate, open their application and press Schedule interview. The candidate is notified automatically.'),
    ],
    'account_faqs': [
        ('I forgot my password. What should I do?', 'On the login page choose Forgot password, enter your email and follow the link we send you. The link works for a limited time. For privacy we show the same message whether or not the email is registered.'),
        ('I did not receive the reset email.', 'Check your spam folder and the spelling of your email. If the problem continues, contact us using the Contact page.'),
        ('How do I add or change my profile picture?', 'Open your profile page, choose a JPG, PNG or WebP picture up to 2 MB and press Upload. You can replace or remove it at any time.'),
    ],
    'application_faqs': [
        ('How do I apply for a job?', 'Open the job, choose one of your uploaded resumes, optionally add a cover letter and press Apply now. You can apply to a job only once.'),
        ('What do the application statuses mean?', 'Submitted, Under Review, Shortlisted, Interview Scheduled, Interview Completed, Selected, Rejected and Withdrawn. Every change is shown in the application\'s history.'),
        ('Can I withdraw an application?', 'Yes, until a final decision is made. Open the application and press Withdraw application.'),
        ('A job looks suspicious. What should I do?', 'Never pay money to get a job. Use Report this job on the job page. An administrator reviews every report.'),
    ],
    'resume_faqs': [
        ('Which resume formats can I upload?', 'PDF, DOC and DOCX up to 5 MB. Your resumes are private. Only you, recruiters you apply to and administrators can download them.'),
        ('What is the Resume Analyzer?', 'It compares a PDF resume with a job and shows an explainable match score, matching and missing skills and suggestions. The score is an estimate and does not guarantee that any employer\'s system will select you.'),
        ('Why can\'t my PDF be analysed?', 'Scanned PDFs (pictures of a page) contain no text and HireFlow does not support OCR. Export a text-based PDF from Word or Google Docs.'),
    ],
    'notification_faqs': [
        ('Where do I see my notifications?', 'Click the bell icon in the top bar to see the latest ones and the unread count, or open View all notifications.'),
        ('How do I mark notifications as read?', 'Use Mark as read on a single notification, Mark all read, or just open the notification.'),
        ('What am I notified about?', 'Application submissions, status changes, interviews, company verification results and, for recruiters, new applications.'),
    ],
}


def help_center(request):
    return render(request, 'support/help.html', FAQS)


def _rate_key(request):
    visitor = request.META.get('REMOTE_ADDR', 'unknown')
    return 'contact:' + hashlib.sha256(visitor.encode()).hexdigest()[:24]  # the address itself is never stored


def contact(request):
    initial = {}
    if request.user.is_authenticated:
        initial = {'full_name': request.user.full_name, 'email': request.user.email}
    form = ContactForm(request.POST or None, initial=initial)
    if request.method == 'POST' and form.is_valid():
        if form.cleaned_data.get('website'):  # honeypot filled in: pretend success, store nothing
            messages.success(request, 'Thank you! Your message has been sent.')
            return redirect('support:contact')
        key = _rate_key(request)
        sent = cache.get(key, 0)
        if sent >= CONTACT_LIMIT:
            messages.error(request, 'You have sent several messages recently. Please try again later.')
        else:
            cache.set(key, sent + 1, CONTACT_WINDOW_SECONDS)
            entry = form.save()
            if settings.CONTACT_NOTIFY_EMAIL and settings.EMAIL_NOTIFICATIONS_ENABLED:
                send_mail(f'HireFlow contact: {entry.subject}',
                          f'From: {entry.full_name} <{entry.email}>\n\n{entry.message}',
                          settings.DEFAULT_FROM_EMAIL, [settings.CONTACT_NOTIFY_EMAIL], fail_silently=True)
            messages.success(request, 'Thank you! Your message has been sent. We will reply by email.')
            return redirect('support:contact')
    return render(request, 'support/contact.html', {'form': form})
