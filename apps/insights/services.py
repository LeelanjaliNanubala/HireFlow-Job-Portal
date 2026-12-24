"""Resume reading/caching, resume analysis and career guidance data."""
from django.db.models import Q

from apps.common.exceptions import ServiceError
from apps.jobs.models import Job

from . import careers, matching
from .models import ResumeAnalysis
from .pdf import resume_text
from .skills import extract_skills, jd_keywords, skill_key


def ensure_resume_skills(resume, allow_extract=True):
    """Skills found in a resume, read once and cached on the Resume row. Returns None if not read yet."""
    if resume.text_status:
        return resume.extracted_skills or []
    if not allow_extract:
        return None
    pdf = resume_text(resume)
    if pdf.status == 'unavailable':  # library missing: do not cache, so it works after installing it
        return []
    resume.text_status = pdf.status
    resume.extracted_skills = extract_skills(pdf.text) if pdf.ok else []
    resume.save(update_fields=['text_status', 'extracted_skills'])
    return resume.extracted_skills


def job_requirements(job):
    """(required skill names, optional skill names, text) of a HireFlow job."""
    links = list(job.job_skills.select_related('skill'))
    required = [link.skill.name for link in links if link.is_required]
    optional = [link.skill.name for link in links if not link.is_required]
    text = ' '.join(filter(None, [job.title, job.description, job.responsibilities]))
    if not required and not optional:  # recruiter did not list skills: use skills named in the text
        required = extract_skills(text)
    return required, optional, text


def analyze_for_candidate(candidate, resume, job=None, job_text=''):
    """Read the resume (PDF), compare it with a job, save and return the analysis. Never changes the resume."""
    pdf = resume_text(resume)
    if not pdf.ok:
        raise ServiceError(pdf.message, 'unreadable_resume', 400)
    if job is not None:
        required, optional, text = job_requirements(job)
        title, source = job.title, ResumeAnalysis.Source.JOB
    else:
        text = job_text
        required, optional = extract_skills(text), []
        title, source = 'Pasted job description', ResumeAnalysis.Source.PASTED
    if not required and not optional and not jd_keywords(text):
        raise ServiceError('We could not find any skills or keywords in this job text. '
                           'Paste the full job description.', 'empty_job', 400)
    result = matching.analyze(pdf.text, required, optional, text)
    result['pages'] = pdf.pages
    result['required_total'] = len(required)
    if resume.text_status == '':  # reuse the reading for the shortlisting assistant cache
        resume.text_status = 'ok'
        resume.extracted_skills = result['parsed']['skills']
        resume.save(update_fields=['text_status', 'extracted_skills'])
    return ResumeAnalysis.objects.create(candidate=candidate, resume=resume, job=job, job_title=title,
                                         source=source, score=result['score'], result=result)


def candidate_skill_sources(profile, preference=None):
    """Skills the candidate has told us about: profile skills, skills in the default PDF resume, skills in projects."""
    profile_skills = [cs.skill.name for cs in profile.candidate_skills.select_related('skill')]
    resume_skills = []
    resume = (profile.resumes.filter(file_type='pdf', is_default=True).first()
              or profile.resumes.filter(file_type='pdf').first())
    if resume is not None:
        resume_skills = ensure_resume_skills(resume) or []
    project_skills = extract_skills(preference.projects) if preference and preference.projects else []
    seen, combined = set(), []
    for name in profile_skills + resume_skills + project_skills:
        if skill_key(name) not in seen:
            seen.add(skill_key(name))
            combined.append(name)
    return {'profile': profile_skills, 'resume': resume_skills, 'projects': project_skills, 'all': combined}


def related_jobs(role, limit=4):
    """Open HireFlow jobs that look related to a role (title words or core skills)."""
    query = Q()
    for word in role['job_keywords']:
        query |= Q(title__icontains=word)
    for name in role['required']:
        query |= Q(skills__name__iexact=name)
    return (Job.objects.public().filter(query).select_related('company').distinct().order_by('-published_at', '-id')[:limit])


def career_guidance(profile, preference):
    sources = candidate_skill_sources(profile, preference)
    interests = preference.interests if preference else []
    preferred = preference.preferred_roles if preference else ''
    recommendations = careers.recommend(sources['all'], interests, preferred)
    for item in recommendations:
        item['jobs'] = list(related_jobs(item['role']))
    return {'sources': sources, 'recommendations': recommendations}
