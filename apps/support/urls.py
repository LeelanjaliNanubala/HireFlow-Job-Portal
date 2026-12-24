from django.urls import path

from . import views

app_name = 'support'

urlpatterns = [
    path('about/', views.about, name='about'),
    path('help/', views.help_center, name='help'),
    path('contact/', views.contact, name='contact'),
]
