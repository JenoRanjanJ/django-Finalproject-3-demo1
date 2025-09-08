# jobs/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Q
from django.contrib import messages  # Add this import
from django.contrib.auth import login
from django.views.generic import CreateView

from .models import Job, Application, EmployerProfile, ApplicantProfile
from .forms import JobForm, ApplicationForm, JobSearchForm, EmployerProfileForm, UserRegistrationForm

class JobListView(ListView):
    model = Job
    template_name = 'jobs/job_list.html'
    context_object_name = 'jobs'
    paginate_by = 10
    
    def get_queryset(self):
        queryset = Job.objects.filter(is_active=True).order_by('-created_at')
        
        # Filtering
        keyword = self.request.GET.get('keyword')
        location = self.request.GET.get('location')
        
        if keyword:
            queryset = queryset.filter(
                Q(title__icontains=keyword) | 
                Q(description__icontains=keyword) |
                Q(company__icontains=keyword) |
                Q(requirements__icontains=keyword)
            )
        
        if location:
            queryset = queryset.filter(location__icontains=location)
            
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = JobSearchForm(self.request.GET or None)
        return context

class JobDetailView(DetailView):
    model = Job
    template_name = 'jobs/job_detail.html'
    context_object_name = 'job'

class JobCreateView(LoginRequiredMixin, CreateView):
    model = Job
    form_class = JobForm
    template_name = 'jobs/job_form.html'
    success_url = reverse_lazy('jobs:job_list')
    
    def form_valid(self, form):
        form.instance.posted_by = self.request.user
        messages.success(self.request, 'Job posted successfully!')
        return super().form_valid(form)

class JobUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Job
    form_class = JobForm
    template_name = 'jobs/job_form.html'
    success_url = reverse_lazy('jobs:job_list')
    
    def test_func(self):
        job = self.get_object()
        return self.request.user == job.posted_by
    
    def form_valid(self, form):
        messages.success(self.request, 'Job updated successfully!')
        return super().form_valid(form)

class JobDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Job
    template_name = 'jobs/job_confirm_delete.html'
    success_url = reverse_lazy('jobs:job_list')
    
    def test_func(self):
        job = self.get_object()
        return self.request.user == job.posted_by
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Job deleted successfully!')
        return super().delete(request, *args, **kwargs)

class UserRegistrationView(CreateView):
    form_class = UserRegistrationForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('jobs:job_list')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, 'Account created successfully!')
        return response

@login_required
def apply_to_job(request, pk):
    job = get_object_or_404(Job, pk=pk)
    
    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            application.save()
            
            # Send confirmation email
            send_mail(
                'Application Submitted Successfully',
                f'Your application for {job.title} at {job.company} has been submitted successfully.',
                settings.DEFAULT_FROM_EMAIL,
                [request.user.email],
                fail_silently=False,
            )
            
            messages.success(request, 'Application submitted successfully!')
            return redirect('jobs:job_detail', pk=job.pk)
    else:
        form = ApplicationForm()
    
    return render(request, 'jobs/application_form.html', {'form': form, 'job': job})

@login_required
def dashboard(request):
    if hasattr(request.user, 'employerprofile'):
        # Employer dashboard
        jobs = Job.objects.filter(posted_by=request.user)
        applications = Application.objects.filter(job__posted_by=request.user)
        pending_applications = applications.filter(status='pending')
        
        context = {
            'jobs': jobs,
            'applications': applications,
            'pending_applications': pending_applications,
        }
        return render(request, 'jobs/dashboard_employer.html', context)
    else:
        # Applicant dashboard
        applications = Application.objects.filter(applicant=request.user)
        pending_applications = applications.filter(status='pending')
        accepted_applications = applications.filter(status='accepted')
        
        context = {
            'applications': applications,
            'pending_applications': pending_applications,
            'accepted_applications': accepted_applications,
        }
        return render(request, 'jobs/dashboard_applicant.html', context)

@login_required
def withdraw_application(request, pk):
    application = get_object_or_404(Application, pk=pk, applicant=request.user)
    application.delete()
    messages.success(request, 'Application withdrawn successfully!')
    return redirect('jobs:dashboard')

@login_required
def update_employer_profile(request):
    # Check if user is an employer
    if not hasattr(request.user, 'employerprofile'):
        messages.error(request, 'You need to be an employer to access this page.')
        return redirect('jobs:dashboard')
    
    profile = get_object_or_404(EmployerProfile, user=request.user)
    
    if request.method == 'POST':
        form = EmployerProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('jobs:dashboard')
    else:
        form = EmployerProfileForm(instance=profile)
    
    return render(request, 'jobs/employer_profile.html', {'form': form})