"""Find the main parts of a resume text: contact details, sections and skills (simple rules, no guessing)."""
import re

from .skills import extract_skills

EMAIL_RE = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')
PHONE_RE = re.compile(r'(?:\+\d{1,3}[\s-]?)?(?<!\d)\d{10}(?!\d)|(?:\+\d{1,3}[\s-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}')

HEADINGS = {
    'summary': {'summary', 'professional summary', 'objective', 'career objective', 'profile', 'about me'},
    'education': {'education', 'academic background', 'academics', 'educational qualification',
                  'educational qualifications', 'qualifications'},
    'experience': {'experience', 'work experience', 'professional experience', 'employment history', 'internship',
                   'internships', 'work history'},
    'projects': {'projects', 'academic projects', 'personal projects', 'project work', 'key projects'},
    'certifications': {'certifications', 'certification', 'certificates', 'courses', 'licenses',
                       'training and certifications'},
    'skills': {'skills', 'technical skills', 'key skills', 'core competencies', 'skills summary'},
}
_HEADING_LOOKUP = {name: section for section, names in HEADINGS.items() for name in names}
SECTION_ORDER = ['summary', 'education', 'experience', 'projects', 'certifications', 'skills']
SECTION_LABELS = {'summary': 'Summary', 'education': 'Education', 'experience': 'Work experience',
                  'projects': 'Projects', 'certifications': 'Certifications', 'skills': 'Skills section'}


def _heading_of(line):
    cleaned = re.sub(r'[^a-z ]', '', line.lower()).strip()
    if 0 < len(line) <= 40:
        return _HEADING_LOOKUP.get(cleaned)
    return None


def split_sections(text):
    sections, current = {}, None
    for raw in (text or '').splitlines():
        line = ' '.join(raw.split())
        if not line:
            continue
        heading = _heading_of(line)
        if heading:
            current = heading
            sections.setdefault(current, [])
        elif current:
            sections[current].append(line)
    return sections


def mask_email(email):
    name, _, domain = email.partition('@')
    return f'{name[:1]}***@{domain}'


def mask_phone(phone):
    digits = re.sub(r'\D', '', phone)
    return '******' + digits[-4:]


def guess_name(text):
    for raw in (text or '').splitlines()[:6]:
        line = ' '.join(raw.split())
        words = line.split(' ')
        if 2 <= len(words) <= 4 and all(re.fullmatch(r"[A-Za-z.'-]+", w) for w in words) and not _heading_of(line):
            return line
    return ''


def parse_resume(text):
    """Returns a small summary of the resume. Contact details are stored masked."""
    email = EMAIL_RE.search(text or '')
    phone = PHONE_RE.search(text or '')
    sections = split_sections(text)
    found = {}
    for key in SECTION_ORDER:
        lines = sections.get(key, [])
        found[key] = {'found': key in sections and bool(lines), 'count': len(lines),
                      'preview': [line[:140] for line in lines[:4]]}
    return {
        'name': guess_name(text),
        'email': mask_email(email.group(0)) if email else '',
        'phone': mask_phone(phone.group(0)) if phone else '',
        'sections': found,
        'skills': extract_skills(text),
        'has_numbers': bool(re.search(r'\d+\s?%|\b\d{2,}\b', ' '.join(sections.get('experience', []) +
                                                                       sections.get('projects', [])))),
        'word_count': len((text or '').split()),
    }
