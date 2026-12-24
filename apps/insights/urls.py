from django.urls import path

from . import views

app_name = 'insights'

urlpatterns = [
    path('resume-analyzer/', views.analyzer, name='analyzer'),
    path('resume-analyzer/history/', views.analysis_list, name='analysis_list'),
    path('resume-analyzer/<int:pk>/', views.analysis_detail, name='analysis_detail'),
    path('resume-analyzer/<int:pk>/delete/', views.analysis_delete, name='analysis_delete'),
    path('career-guidance/', views.career, name='career'),
    path('career-guidance/preferences/', views.career_preferences, name='career_preferences'),
]
