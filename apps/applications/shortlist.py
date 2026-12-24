"""Recruiter shortlisting assistant: a transparent skills comparison between applicants and a job.

Score (0-100) uses ONLY skills:
  * the job's REQUIRED skills found in the candidate's profile skills or PDF resume   -> main score
  * the job's OPTIONAL skills                                                        -> a bonus of up to 10 points
Missing optional skills never lower the main score. Name, photo, gender, age, location and similar personal
details are not used. The assistant only sorts and explains; recruiters decide who is shortlisted or rejected.
"""
from apps.insights.services import ensure_resume_skills
from apps.insights.skills import skill_key

EXTRACTION_BUDGET = 40  # resumes read per page view; the rest are read on the next refresh


def job_skill_lists(job):
    links = list(job.job_skills.all())
    required = [link.skill.name for link in links if link.is_required]
    optional = [link.skill.name for link in links if not link.is_required]
    return required, optional


def score_applicant(required, optional, profile_keys, resume_keys):
    """Returns (score, matched, missing, optional_matched, detail per required skill)."""
    detail = []
    for name in required:
        key = skill_key(name)
        in_profile, in_resume = key in profile_keys, key in resume_keys
        detail.append({'name': name, 'ok': in_profile or in_resume,
                       'source': 'profile + resume' if (in_profile and in_resume) else
                                 'profile' if in_profile else 'resume' if in_resume else ''})
    matched = [d['name'] for d in detail if d['ok']]
    missing = [d['name'] for d in detail if not d['ok']]
    optional_matched = [n for n in optional if skill_key(n) in profile_keys or skill_key(n) in resume_keys]
    required_cov = len(matched) / len(required) if required else 0
    if optional:
        score = round(90 * required_cov + 10 * len(optional_matched) / len(optional))
    else:
        score = round(100 * required_cov)
    return score, matched, missing, optional_matched, detail


def explain(job, required, matched, missing, optional_matched, resume_status):
    if not required:
        return 'This job has no required skills listed, so it cannot be scored.'
    if not missing:
        text = f'Has all {len(required)} required skills ({", ".join(matched)}).'
    else:
        text = (f'Has {len(matched)} of {len(required)} required skills'
                + (f' ({", ".join(matched)})' if matched else '') + f'. Missing: {", ".join(missing)}.')
    if optional_matched:
        text += f' Also has optional: {", ".join(optional_matched)}.'
    if resume_status in ('scanned', 'unsupported', 'encrypted', 'unreadable'):
        text += ' Resume text could not be read, so only profile skills were used.'
    return text


def build_rows(job, applications):
    """One row per application. `applications` must have candidate__user, resume and candidate skills prefetched."""
    required, optional = job_skill_lists(job)
    budget, pending, rows = EXTRACTION_BUDGET, 0, []
    for application in applications:
        resume = application.resume
        was_cached = bool(resume and resume.text_status)
        resume_skills = ensure_resume_skills(resume, allow_extract=budget > 0) if resume else []
        if resume_skills is None:
            pending += 1
            resume_skills = []
        elif not was_cached:  # the resume was read just now: it uses up part of this page's reading budget
            budget -= 1
        profile_keys = {skill_key(cs.skill.name) for cs in application.candidate.candidate_skills.all()}
        resume_keys = {skill_key(name) for name in resume_skills}
        score, matched, missing, optional_matched, detail = score_applicant(required, optional, profile_keys, resume_keys)
        rows.append({
            'application': application, 'candidate': application.candidate, 'score': score, 'matched': matched,
            'missing': missing, 'optional_matched': optional_matched, 'detail': detail,
            'resume_status': getattr(resume, 'text_status', ''),
            'explanation': explain(job, required, matched, missing, optional_matched, getattr(resume, 'text_status', '')),
            'experience': application.candidate.years_experience,
        })
    return rows, {'required': required, 'optional': optional, 'pending': pending}
