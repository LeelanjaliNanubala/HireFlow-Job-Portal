from django.urls import path

from . import views

app_name = 'companies'

urlpatterns = [
    path('', views.company_list, name='list'),
    path('it/', views.it_companies, name='it'),
    path('non-it/', views.non_it_companies, name='non_it'),
    path('my-company/', views.company_edit, name='edit'),
    path('<int:pk>/', views.company_detail, name='detail'),
]
