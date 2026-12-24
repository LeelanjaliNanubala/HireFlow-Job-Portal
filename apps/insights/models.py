from django.db import models

from .careers import TRACKS


class ResumeAnalysis(models.Model):
    """One saved resume-vs-job analysis. Private to the candidate. The full resume text is NOT stored."""

    class Source(models.TextChoices):
        JOB = 'job', 'HireFlow job'
        PASTED = 'pasted', 'Pasted description'

    candidate = models.ForeignKey('candidates.CandidateProfile', on_delete=models.CASCADE,
                                  related_name='resume_analyses')
    resume = models.ForeignKey('candidates.Resume', on_delete=models.CASCADE, related_name='analyses')
    job = models.ForeignKey('jobs.Job', null=True, blank=True, on_delete=models.SET_NULL, related_name='+')
    job_title = models.CharField(max_length=200)
    source = models.CharField(max_length=10, choices=Source.choices)
    score = models.PositiveSmallIntegerField()
    result = models.JSONField()  # matched/missing skills, score parts, suggestions, masked contact details
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'resume analyses'

    def __str__(self):
        return f'{self.candidate} - {self.job_title}: {self.score}'


class CareerPreference(models.Model):
    """What the candidate told us for career guidance (interests, preferred roles, level, projects)."""

    class Level(models.TextChoices):
        FRESHER = 'fresher', 'Fresher (no work experience)'
        UP_TO_ONE = 'up_to_1', 'Up to 1 year'
        ONE_TO_THREE = '1_to_3', '1 to 3 years'

    candidate = models.OneToOneField('candidates.CandidateProfile', on_delete=models.CASCADE,
                                     related_name='career_preference')
    interests = models.JSONField(default=list, blank=True)  # list of track keys, see careers.TRACKS
    preferred_roles = models.CharField(max_length=300, blank=True)
    experience_level = models.CharField(max_length=10, choices=Level.choices, default=Level.FRESHER)
    projects = models.TextField(blank=True, max_length=3000)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Career preferences of {self.candidate}'

    def interest_labels(self):
        labels = dict(TRACKS)
        return [labels[key] for key in self.interests if key in labels]
