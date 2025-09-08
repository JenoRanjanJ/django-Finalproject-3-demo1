# jobs/urls.py
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

app_name = 'jobs'

urlpatterns = [
    path('', views.JobListView.as_view(), name='job_list'),
    path('job/<int:pk>/', views.JobDetailView.as_view(), name='job_detail'),
    path('job/new/', views.JobCreateView.as_view(), name='job_create'),
    path('job/<int:pk>/update/', views.JobUpdateView.as_view(), name='job_update'),
    path('job/<int:pk>/delete/', views.JobDeleteView.as_view(), name='job_delete'),
    path('job/<int:pk>/apply/', views.apply_to_job, name='job_apply'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('application/<int:pk>/withdraw/', views.withdraw_application, name='withdraw_application'),
    path('employer/profile/', views.update_employer_profile, name='employer_profile'),
    # jobs/urls.py (add this pattern)
path('employer/profile/', views.update_employer_profile, name='employer_profile'),
]