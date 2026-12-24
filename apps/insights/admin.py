from django.contrib import admin

from .models import CareerPreference, ResumeAnalysis


@admin.register(ResumeAnalysis)
class ResumeAnalysisAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'job_title', 'score', 'created_at')
    readonly_fields = ('candidate', 'resume', 'job', 'job_title', 'source', 'score', 'result', 'created_at')


admin.site.register(CareerPreference)
