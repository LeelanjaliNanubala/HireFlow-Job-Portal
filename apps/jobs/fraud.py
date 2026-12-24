"""Automated indicators for suspicious job postings.

IMPORTANT: this is a transparent rule checklist, not proof of fraud and not machine learning. A High/Medium result only
means "an administrator should take a look". Many honest postings trigger a few weak indicators, so nothing is hidden or
removed automatically. The final decision is always made by an administrator.
"""
import re
from urllib.parse import urlparse

PAYMENT_RE = re.compile(
    r'registration fee|security deposit|processing fee|training fee|interview fee|joining fee|refundable|'
    r'pay (?:a |an |the )?(?:small )?(?:fee|amount|deposit)|send money|advance payment|kit fee|'
    r'(?:pay|deposit|transfer)\s*(?:rs\.?|inr|₹)\s*\d', re.I)
SENSITIVE_RE = re.compile(
    r'aadhaar|aadhar|pan card|bank account|account number|\botp\b|passport copy|credit card|debit card|\bcvv\b|net banking|'
    r'card number', re.I)
MESSAGING_RE = re.compile(r'whatsapp|telegram|signal app|wa\.me', re.I)
UNREALISTIC_RE = re.compile(
    r'guaranteed (?:job|income|salary|placement)|100% (?:job|placement)|earn up to|'
    r'earn\s*(?:rs\.?|inr|₹)?\s*\d[\d,]*\s*(?:per|/|a)\s*(?:day|week)|get rich|easy money|work (?:only )?\d hours? (?:a|per) day.*earn|'
    r'no (?:interview|experience|skills?) (?:is )?(?:needed|required).{0,40}(?:lakh|salary|earn)', re.I)
PRESSURE_RE = re.compile(r'limited seats|urgent(?:ly)? hiring|apply immediately|offer valid|today only|join immediately|hurry', re.I)
URL_RE = re.compile(r'https?://[^\s<>"\')]+|www\.[^\s<>"\')]+', re.I)
EMAIL_RE = re.compile(r'[\w.+-]+@([\w-]+(?:\.[\w-]+)+)')
SHORTENERS = ('bit.ly', 'tinyurl.com', 'goo.gl', 't.co', 'cutt.ly', 'rb.gy', 'is.gd', 'wa.me', 'shorturl.at', 'tiny.cc')
FREE_MAIL = ('gmail.com', 'yahoo.com', 'yahoo.in', 'outlook.com', 'hotmail.com', 'rediffmail.com', 'ymail.com', 'proton.me',
             'protonmail.com')

LEVELS = (('high', 50), ('medium', 25), ('low', 0))


def _host(url):
    url = url if url.startswith('http') else 'http://' + url
    return (urlparse(url).hostname or '').lower().removeprefix('www.')


def _indicator(code, label, detail, weight):
    return {'code': code, 'label': label, 'detail': detail, 'weight': weight}


def assess_job(job):
    """Return {'level', 'score', 'indicators'} for a Job-like object (needs title, description, ... and .company)."""
    text = ' '.join(filter(None, [getattr(job, 'title', ''), getattr(job, 'description', ''),
                                  getattr(job, 'responsibilities', '')]))
    company = job.company
    indicators = []

    if PAYMENT_RE.search(text):
        indicators.append(_indicator('payment', 'Asks for money',
                                     'The posting mentions a fee, deposit or payment. Genuine employers do not charge candidates to apply or interview.', 40))
    if SENSITIVE_RE.search(text):
        indicators.append(_indicator('sensitive', 'Asks for sensitive documents or banking details',
                                     'The posting asks for ID, bank or card details or an OTP, which is not normal at the application stage.', 30))
    if UNREALISTIC_RE.search(text):
        indicators.append(_indicator('unrealistic_text', 'Unrealistic promises',
                                     'Wording such as "guaranteed income" or earning a fixed amount per day.', 25))
    salary_max = getattr(job, 'salary_max', None)
    if (salary_max and getattr(job, 'salary_currency', 'INR') == 'INR' and getattr(job, 'experience_max', 0) <= 1
            and salary_max > 3000000):
        indicators.append(_indicator('unrealistic_salary', 'Unusually high salary for an entry-level role',
                                     f'Salary up to {salary_max:,} for a job needing at most {job.experience_max} year(s) of experience.', 20))

    urls = URL_RE.findall(text)
    short = [u for u in urls if any(_host(u) == s or _host(u).endswith('.' + s) for s in SHORTENERS)]
    if short:
        indicators.append(_indicator('short_links', 'Shortened links',
                                     'The posting contains shortened links that hide the real destination.', 20))
    company_host = _host(company.website) if getattr(company, 'website', '') else ''
    other_links = [u for u in urls if u not in short and company_host and company_host not in _host(u)]
    if other_links:
        indicators.append(_indicator('external_links', 'Links to other websites',
                                     'The posting links to a website that is not the company website.', 10))

    emails = EMAIL_RE.findall(text)
    free = [d for d in emails if d.lower() in FREE_MAIL]
    if free:
        indicators.append(_indicator('free_email', 'Free email address as contact',
                                     'Applicants are asked to write to a free email service instead of a company address. '
                                     'Small genuine companies sometimes do this, so treat it as a weak sign.', 15))
    mismatched = [d for d in emails if d.lower() not in FREE_MAIL and company_host and company_host not in d.lower()
                  and not d.lower().endswith('.' + company_host)]
    if mismatched:
        indicators.append(_indicator('email_domain', 'Contact email domain differs from the company website',
                                     'The email domain does not match the company website.', 15))
    if MESSAGING_RE.search(text):
        indicators.append(_indicator('messaging', 'Asks to continue on a messaging app',
                                     'The posting asks candidates to contact or interview through WhatsApp/Telegram.', 15))
    if PRESSURE_RE.search(text):
        indicators.append(_indicator('pressure', 'Pressure wording', 'Phrases that push candidates to act immediately.', 5))

    if not getattr(company, 'is_verified', False):
        indicators.append(_indicator('unverified', 'Company is not verified', 'An administrator has not verified this company.', 10))
    missing = [label for label, value in (('website', getattr(company, 'website', '')),
                                          ('description', getattr(company, 'description', ''))) if not value]
    if missing:
        indicators.append(_indicator('thin_company', 'Incomplete company profile',
                                     'The company profile has no ' + ' and no '.join(missing) + '.', 5 * len(missing)))
    if len((getattr(job, 'description', '') or '').strip()) < 80:
        indicators.append(_indicator('vague', 'Very short job description',
                                     'The description is too short to tell what the job involves.', 10))

    score = min(100, sum(item['weight'] for item in indicators))
    level = next(name for name, minimum in LEVELS if score >= minimum)
    return {'level': level, 'score': score, 'indicators': indicators}
