"""Helper functions that create test data (used by the automated tests)."""
import atexit
import datetime
import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile

from apps.accounts.models import User
from apps.candidates.models import CandidateProfile, Resume
from apps.companies.models import Company, RecruiterProfile
from apps.jobs.models import Job

PASSWORD = 'Str0ng-Pass!word'
PDF_BYTES = b'%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n'

# Resumes written during tests go to a temporary folder that is deleted afterwards.
TEST_MEDIA_ROOT = tempfile.mkdtemp(prefix='hireflow_test_media_')
atexit.register(shutil.rmtree, TEST_MEDIA_ROOT, ignore_errors=True)


def make_candidate(email='candidate@example.com', name='Test Candidate'):
    user = User.objects.create_user(email=email, password=PASSWORD, full_name=name, role=User.Role.CANDIDATE)
    profile = CandidateProfile.objects.create(user=user)
    return user, profile


def make_recruiter(email='recruiter@example.com', company_name='Acme Corp', verified=True):
    company = Company.objects.create(
        name=company_name,
        verification_status=Company.Verification.VERIFIED if verified else Company.Verification.PENDING)
    user = User.objects.create_user(email=email, password=PASSWORD, full_name='Test Recruiter',
                                    role=User.Role.RECRUITER)
    RecruiterProfile.objects.create(user=user, company=company, designation='HR')
    return user, company


def make_admin(email='admin@example.com'):
    return User.objects.create_superuser(email=email, password=PASSWORD, full_name='Test Admin')


def make_job(company, user=None, **overrides):
    values = dict(title='Python Developer', description='Build things with Django.', location='Hyderabad',
                  employment_type=Job.EmploymentType.FULL_TIME, experience_min=0, experience_max=3,
                  deadline=datetime.date.today() + datetime.timedelta(days=30),
                  status=Job.Status.PUBLISHED, created_by=user)
    values.update(overrides)
    return Job.objects.create(company=company, **values)


def make_resume(profile, name='cv.pdf', content=PDF_BYTES):
    resume = Resume(candidate=profile, original_name=name, file_type='pdf', file_size=len(content),
                    is_default=not profile.resumes.exists())
    resume.file = SimpleUploadedFile(name, content, content_type='application/pdf')
    resume.save()
    return resume


def make_text_pdf(text):
    """Bytes of a small text PDF (needs pypdf). Empty text gives a blank page, like a scanned resume."""
    import io

    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    if text:
        lines = [line.replace('(', '').replace(')', '') for line in text.split('\n')]
        stream = DecodedStreamObject()
        stream.set_data(('BT /F1 11 Tf 40 750 Td 14 TL ' + ' '.join(f'({line}) Tj T*' for line in lines) + ' ET').encode())
        font = DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'),
                                 NameObject('/BaseFont'): NameObject('/Helvetica')})
        page[NameObject('/Resources')] = DictionaryObject(
            {NameObject('/Font'): DictionaryObject({NameObject('/F1'): writer._add_object(font)})})
        page[NameObject('/Contents')] = writer._add_object(stream)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def make_png_bytes(size=(300, 200), color=(20, 120, 200)):
    import io

    from PIL import Image
    buffer = io.BytesIO()
    Image.new('RGB', size, color).save(buffer, 'PNG')
    return buffer.getvalue()


SAMPLE_RESUME_TEXT = """Asha Rao
asha.rao@example.com | +91 9876543210
EDUCATION
B.Tech Computer Science, ABC University, 2022
SKILLS
Python, SQL, Git
PROJECTS
Built a student portal with Python and SQL, used by 200 students. Reduced page load time by 30%.
Used Git for version control in a team of 4 and documented the work for reviewers to follow easily.
"""
