"""Explainable resume-to-job matching. The score is simple arithmetic you can read on the report page.

Score parts (only parts that can be measured are used; the points are rescaled to 100):
  * Required skills found in the resume      60 points
  * Other keywords from the job text         25 points (optional skills + frequent words in the job description)
  * Resume structure (contact, sections)     15 points
"""
from .resume_parser import parse_resume
from .skills import canonical_name, jd_keywords, skill_present, stem, text_stems

STRUCTURE_POINTS = {'email': 3, 'phone': 2, 'education': 4, 'experience_or_projects': 4, 'skills': 2}


def score_label(score):
    if score >= 70:
        return 'Strong match'
    if score >= 40:
        return 'Moderate match'
    return 'Low match'


def analyze(resume_text, required, optional=(), job_text=''):
    """Compare resume text with a job. `required`/`optional` are skill names; `job_text` feeds keyword matching."""
    parsed = parse_resume(resume_text)
    required = _unique(required)
    optional = [name for name in _unique(optional) if name.lower() not in {r.lower() for r in required}]

    matched = [name for name in required if skill_present(resume_text, name)]
    missing = [name for name in required if name not in matched]
    opt_matched = [name for name in optional if skill_present(resume_text, name)]
    opt_missing = [name for name in optional if name not in opt_matched]

    keywords = jd_keywords(job_text, exclude_skills=required + optional)
    resume_stems = text_stems(resume_text)
    kw_found = [word for word in keywords if stem(word) in resume_stems]
    kw_missing = [word for word in keywords if word not in kw_found]

    components = []
    if required:
        components.append({'key': 'skills', 'label': 'Required skills', 'max': 60,
                           'earned': round(60 * len(matched) / len(required), 1),
                           'detail': f'{len(matched)} of {len(required)} required skills found in your resume'})
    pool = len(optional) + len(keywords)
    if pool:
        found = len(opt_matched) + len(kw_found)
        components.append({'key': 'keywords', 'label': 'Other job keywords', 'max': 25,
                           'earned': round(25 * found / pool, 1),
                           'detail': f'{found} of {pool} other skills/keywords from the job found'})
    structure = _structure_points(parsed)
    components.append({'key': 'structure', 'label': 'Resume structure', 'max': 15, 'earned': structure[0],
                       'detail': structure[1]})

    total_max = sum(c['max'] for c in components)
    score = round(100 * sum(c['earned'] for c in components) / total_max)
    return {
        'score': score,
        'label': score_label(score),
        'components': components,
        'matched': matched, 'missing': missing,
        'optional_matched': opt_matched, 'optional_missing': opt_missing,
        'keywords_found': kw_found, 'keywords_missing': kw_missing,
        'parsed': parsed,
        'suggestions': build_suggestions(parsed, missing, opt_missing, kw_missing),
    }


def _unique(names):
    seen, result = set(), []
    for name in names:
        cleaned = canonical_name(name)
        if cleaned and cleaned.lower() not in seen:
            seen.add(cleaned.lower())
            result.append(cleaned)
    return result


def _structure_points(parsed):
    sections = parsed['sections']
    earned, notes = 0, []
    checks = [
        ('email', bool(parsed['email']), 'email'),
        ('phone', bool(parsed['phone']), 'phone number'),
        ('education', sections['education']['found'], 'Education section'),
        ('experience_or_projects', sections['experience']['found'] or sections['projects']['found'],
         'Experience or Projects section'),
        ('skills', sections['skills']['found'], 'Skills section'),
    ]
    present = []
    for key, ok, label in checks:
        if ok:
            earned += STRUCTURE_POINTS[key]
            present.append(label)
    missing = [label for key, ok, label in checks if not ok]
    detail = 'Found: ' + (', '.join(present) if present else 'nothing')
    if missing:
        detail += '. Not found: ' + ', '.join(missing)
    return earned, detail


def build_suggestions(parsed, missing, opt_missing, kw_missing):
    tips = []
    if missing:
        tips.append('The job asks for: ' + ', '.join(missing) + '. Add a skill to your resume only if you really have '
                    'it. If you are still learning it, mention the course or project where you used it.')
    elif opt_missing:
        tips.append('Nice-to-have skills not found: ' + ', '.join(opt_missing[:6]) + '. Add them only if they are true.')
    if kw_missing:
        tips.append('Words used often in the job text but not in your resume: ' + ', '.join(kw_missing[:8])
                    + '. Use the ones that honestly describe your work.')
    sections = parsed['sections']
    if not parsed['email']:
        tips.append('Add a professional email address near the top of your resume.')
    if not parsed['phone']:
        tips.append('Add a phone number near the top of your resume.')
    if not sections['education']['found']:
        tips.append('Add a clear "Education" heading with your degree, college and year.')
    if not (sections['experience']['found'] or sections['projects']['found']):
        tips.append('Add a "Projects" or "Experience" section. Freshers can list academic projects and internships.')
    if not sections['skills']['found']:
        tips.append('Add a "Skills" section that lists your tools and technologies, one clear line each.')
    if (sections['experience']['found'] or sections['projects']['found']) and not parsed['has_numbers']:
        tips.append('Add measurable results where true, for example "reduced report time by 30%".')
    if parsed['word_count'] < 150:
        tips.append('Your resume has very little text. Describe what you did in each project or role.')
    if not tips:
        tips.append('Your resume covers the basics. Re-read the job text and make sure your best examples come first.')
    return tips
