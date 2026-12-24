# HireFlow enhancements: final report

This update adds the 11 requested enhancements to the existing project. Nothing was removed, renamed or rewritten: all
changes to existing files are small additions (listed below), and existing URLs, models, permissions, roles and dashboards
are unchanged.

> **Honest testing status.** The environment that produced this update has no Django and no internet, so
> `python manage.py check`, `makemigrations`, `migrate` and `test` could **not** be run there. See section 11.

## 1. Implemented features
| # | Feature | Summary |
|---|---|---|
| 1 | Password show/hide | An eye button appears on every password field (login, both registrations, password-reset confirm) through the shared form partial. Existing validation is unchanged. |
| 2 | Forgot password | Already built with Django's built-in views; now documented and tested (same answer for unknown emails, expiry message, configurable lifetime `PASSWORD_RESET_TIMEOUT_SECONDS`, SMTP set-up below). |
| 3 | Profile pictures | Candidates and recruiters upload, replace and remove a picture. It is checked with Pillow, stripped of hidden metadata, shrunk and stored as JPEG in the private folder; only the owner and administrators can view it; default letter avatar otherwise. |
| 4 | Companies: IT / Non-IT | Companies menu with IT and Non-IT sections (verified companies, open-job counts, details and jobs of a company). New `Company.sector` field. |
| 5 | Notification dropdown | Bell dropdown with the 5 latest notifications, unread count, mark one / mark all read, empty state. Reuses the existing notifications app. |
| 6 | Logo and branding | New SVG logo (light and dark-background versions) and favicon in the navbar, footer, login, registration and reset pages. |
| 7 | About, Contact, Help | New `support` app: About page, categorised accordion Help Center, Contact form (validated, honeypot, rate limit, stored privately, admin message list). Footer links added. |
| 8 | Resume analyzer and ATS-style score | Reads a PDF resume (pypdf), finds contact details, sections and skills, compares with a HireFlow job or a pasted description and shows an explainable 0-100 score, matching/missing skills, keywords and suggestions. Scanned PDFs are refused with an OCR explanation. |
| 9 | Fake job detection | "Report this job" (6 categories, one report per user per job, 5 per day), automated rule-based indicators (Low/Medium/High with reasons), admin "Reported jobs" review (dismiss / hide / close, audit log, reporter notified). Nothing is automatic. |
| 10 | Recruiter shortlisting assistant | "Smart view" on each job's applicants: skills comparison matrix, score, explanation, filters and sorting, Shortlist/Reject buttons that use the existing status workflow. Company-scoped. |
| 11 | Career guidance | Interests / preferred roles / level / projects form; suggests entry-level roles with why, core and missing skills, learning topics, project ideas, roadmap and related open jobs. |

**Important honesty notes**
* The resume score, fake-job indicators, shortlisting score and career fit are **transparent rule-based calculations**
  (keyword/skill matching and checklists). They are *not* machine learning or an LLM and are not described as AI in the pages.
  No external AI service is used, so there is no API key and no cost.
* Scores are decision support. They never accuse a company, hide a job or shortlist/reject anyone automatically.

## 2. Modified existing files (54)
- `.env.example`
- `apps/accounts/forms.py`
- `apps/accounts/models.py`
- `apps/accounts/serializers.py`
- `apps/accounts/services.py`
- `apps/accounts/tests.py`
- `apps/accounts/urls.py`
- `apps/accounts/views.py`
- `apps/analytics/urls.py`
- `apps/analytics/views.py`
- `apps/applications/tests.py`
- `apps/applications/urls.py`
- `apps/applications/views.py`
- `apps/candidates/models.py`
- `apps/common/factories.py`
- `apps/common/templatetags/hf_extras.py`
- `apps/companies/admin.py`
- `apps/companies/forms.py`
- `apps/companies/models.py`
- `apps/companies/tests.py`
- `apps/companies/urls.py`
- `apps/companies/views.py`
- `apps/jobs/admin.py`
- `apps/jobs/forms.py`
- `apps/jobs/models.py`
- `apps/jobs/tests.py`
- `apps/jobs/urls.py`
- `apps/jobs/views.py`
- `apps/notifications/context_processors.py`
- `apps/notifications/tests.py`
- `apps/notifications/urls.py`
- `apps/notifications/views.py`
- `config/settings.py`
- `config/urls.py`
- `requirements.txt`
- `static/css/hireflow.css`
- `static/js/main.js`
- `templates/accounts/login.html`
- `templates/accounts/password_reset_complete.html`
- `templates/accounts/password_reset_confirm.html`
- `templates/accounts/password_reset_done.html`
- `templates/accounts/password_reset_form.html`
- `templates/accounts/register_candidate.html`
- `templates/accounts/register_recruiter.html`
- `templates/admin_dashboard/_nav.html`
- `templates/base.html`
- `templates/candidate/dashboard.html`
- `templates/candidate/profile.html`
- `templates/notifications/list.html`
- `templates/partials/form_fields.html`
- `templates/public/company_detail.html`
- `templates/public/job_detail.html`
- `templates/recruiter/applicants.html`
- `templates/recruiter/dashboard.html`

## 3. New files (51)
- `apps/accounts/images.py`
- `apps/applications/shortlist.py`
- `apps/companies/management/__init__.py`
- `apps/companies/management/commands/__init__.py`
- `apps/companies/management/commands/classify_companies.py`
- `apps/insights/__init__.py`
- `apps/insights/admin.py`
- `apps/insights/apps.py`
- `apps/insights/careers.py`
- `apps/insights/forms.py`
- `apps/insights/matching.py`
- `apps/insights/migrations/__init__.py`
- `apps/insights/models.py`
- `apps/insights/pdf.py`
- `apps/insights/resume_parser.py`
- `apps/insights/services.py`
- `apps/insights/skills.py`
- `apps/insights/tests.py`
- `apps/insights/urls.py`
- `apps/insights/views.py`
- `apps/jobs/fraud.py`
- `apps/support/__init__.py`
- `apps/support/admin.py`
- `apps/support/apps.py`
- `apps/support/forms.py`
- `apps/support/migrations/__init__.py`
- `apps/support/models.py`
- `apps/support/tests.py`
- `apps/support/urls.py`
- `apps/support/views.py`
- `static/images/hireflow-icon.svg`
- `static/images/hireflow-logo-light.svg`
- `static/images/hireflow-logo.svg`
- `templates/accounts/profile.html`
- `templates/admin_dashboard/messages.html`
- `templates/admin_dashboard/reports.html`
- `templates/candidate/analysis_detail.html`
- `templates/candidate/analysis_list.html`
- `templates/candidate/analyzer.html`
- `templates/candidate/career.html`
- `templates/candidate/career_preferences.html`
- `templates/partials/auth_logo.html`
- `templates/partials/avatar.html`
- `templates/partials/profile_picture_card.html`
- `templates/partials/report_job_modal.html`
- `templates/public/company_list.html`
- `templates/recruiter/smart_applicants.html`
- `templates/support/_faq.html`
- `templates/support/about.html`
- `templates/support/contact.html`
- `templates/support/help.html`

## 4. Database changes (all additive, no deletes, no resets)
| App | Change |
|---|---|
| accounts | `User.profile_picture` (ImageField, optional) |
| companies | `Company.sector` (IT / Non-IT, optional, indexed) |
| candidates | `Resume.text_status`, `Resume.extracted_skills` (cache, optional) |
| jobs | new table `JobReport` (unique per job + reporter) |
| support | new table `ContactMessage` |
| insights | new tables `ResumeAnalysis`, `CareerPreference` |

Existing tables only gain optional columns, so existing rows are untouched. Existing companies keep an empty sector and
appear under **Non-IT with a "Type not set yet" note** until classified (see `classify_companies` below).

## 5. Migration instructions (important if you already have a database)
Do **not** replace your project's `migrations` folders and do not delete your database. Apply the update like this:
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt          # adds pypdf and Pillow
python manage.py makemigrations          # creates NEW migration files for accounts, companies, candidates, jobs, support, insights
python manage.py migrate                 # applies them; existing data is kept
python manage.py check
```
Read the `makemigrations` output: it must list only the additions above. If it proposes to create or delete anything else,
stop and send me the output. (If you start from the full ZIP on a **fresh** database the same two commands create everything.)

Optional: suggest IT / Non-IT for your existing companies:
```powershell
python manage.py classify_companies            # dry run, changes nothing
python manage.py classify_companies --apply    # saves only the clear cases
```

## 6. New Python dependencies
`pypdf>=5.0` (reads PDF text) and `Pillow>=11.0` (checks and cleans pictures). No other packages.

## 7. Environment variables (see `.env.example`)
* `PASSWORD_RESET_TIMEOUT_SECONDS` (default 86400): how long reset links stay valid.
* `CONTACT_NOTIFY_EMAIL` (optional): receives an email for each Contact Us message (needs `EMAIL_ENABLED=True`).
* No AI keys are needed. Never put secrets in code.

## 8. AI / local model setup
None required: everything runs locally with plain Python. Optional future step: an LLM could be added behind a switch, but
it would be a paid service and is deliberately **not** included.

## 9. Email configuration (real password-reset emails)
By default emails are printed in the terminal. To send real email edit `.env`:
```
EMAIL_ENABLED=True
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-address@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=HireFlow <your-address@gmail.com>
```
For Gmail create an *App password* (Google account > Security > 2-Step Verification > App passwords) and use it instead of your
normal password. Restart the server after editing `.env`.

## 10. Commands to run locally
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py check
python manage.py test
python manage.py runserver
```
New pages: `/companies/it/`, `/companies/non-it/`, `/about/`, `/contact/`, `/help/`, `/insights/resume-analyzer/`,
`/insights/career-guidance/`, recruiter "Smart view" under each job's applicants, admin `/dashboard/admin/reports/` and `/dashboard/admin/messages/`.

## 11. Testing results (what was and was not verified)
**Executed in the build environment**
* Python syntax check of all 105 changed/new files plus the rest of the project (141 `.py` files): passed.
* Static check of all templates (balanced tags, every `{% url %}` name exists, every include/extends file exists, tag libraries loaded): passed.
* The Django-free logic was really executed: skill detection, resume parsing, the example score (Python/SQL/Git found,
  Django/REST API missing), PDF reading with pypdf (text PDF = ok, blank PDF = "scanned", junk = "unreadable"), image cleaning with
  Pillow (JPEG, max 512 px, non-images rejected), fake-job indicators (obvious scam = High, clean job = Low), career
  recommendations (Python/SQL/Excel + Data interest => Junior Data Analyst first) and the shortlisting arithmetic
  (Candidate A 100, Candidate B 50; optional skills only a bonus).

**Not executed (needs your machine)**: `manage.py check`, `makemigrations`, `migrate`, the Django test suite, MySQL, a real
browser (responsive layout, dropdown, password toggle), real email sending. About 60 new automated tests were written
(accounts, companies, notifications, support, insights, jobs, applications) but **none has been run yet**. Please run
`python manage.py test` and send me any failure with the full traceback.

Existing features (registration, login, dashboards, verification, jobs, applications, interviews, notifications) were not
re-tested at runtime; the edits to existing code are small and additive, and the original tests are unchanged except for additions.

## 12. Remaining limitations
* Only PDF resumes are analysed. Scanned PDFs need OCR, which is not included. DOC/DOCX are not analysed.
* Skills outside the built-in skill list (`apps/insights/skills.py`) can only be matched by name in the Resume analyzer and, in the
  Smart view, only from the candidate's profile skills. You can extend the list.
* The Smart view needs required skills on the job; it reads at most 40 new resumes per page view (refresh to continue).
* Fake-job indicators are heuristics tuned for English text and INR salaries; they can give false alarms or miss scams.
* Career guidance covers about 15 entry-level roles and is general guidance only.
* The contact-form rate limit uses Django's per-process cache; use a shared cache in production.
* Profile pictures are private (owner and administrators). Other users do not see them, by design.
* The company logo upload was not requested and is not included (companies show their initial).
