from django.core.mail import EmailMessage as DjangoEmailMessage
from django import forms
from django.conf import settings
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm, CustomAuthenticationForm, JobForm, JobApplicationForm
from django.urls import reverse, reverse_lazy
from django.views.generic import DetailView, CreateView, UpdateView, ListView
from django.views.generic.base import RedirectView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
from .models import CustomUser, AlumnusProfile, StudentProfile, Job, JobApplication, Category
from .forms import AlumnusProfileForm, StudentProfileForm
from events.models import Event
from stories.models import SuccessStory
from datetime import date


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful. Please log in.')
            return redirect('accounts:login')
        else:
            # Print errors in terminal
            print("Registration failed with errors:", form.errors)

        #also send them to the template via  messages

        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, f"{field}: {error}")
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('accounts:dashboard')
        messages.error(request, 'Invalid credentials. Please try again.')
    else:
        form = CustomAuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})

def user_logout(request):
    logout(request)
    return redirect('accounts:login')

@login_required
def dashboard(request):
    events_count = Event.objects.count()
    jobs_count = Job.objects.filter(is_approved=True).count()
    latest_stories = SuccessStory.objects.order_by('-published_at')[:3]  # latest 3

    context = {
        'events_count': events_count,
        'jobs_count': jobs_count,
        'latest_stories': latest_stories,
    }
    return render(request, 'accounts/dashboard.html', context)

class StudentProfileCreateView(LoginRequiredMixin, CreateView):
    model = StudentProfile
    form_class = StudentProfileForm
    template_name = 'accounts/student_profile_form.html'
    success_url = reverse_lazy('accounts:profile_detail')

    def dispatch(self, request, *args, **kwargs):
        #User already has a student profile
        if hasattr(request.user, 'student_profile'):
            messages.error(request, 'You already have a student profile.')
            return redirect('accounts:profile_detail', pk=request.user.student_profile.pk)
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse('accounts:profile_detail', kwargs={'pk': self.object.pk})
    
class MyProfileCreateView(LoginRequiredMixin, RedirectView):
    """"
    Redirects logged-user to their own profile deatil page.
    """
    permanent = False

    def get_redirect_url(self, request, *args, **kwargs):
        user = request.user

        #Alumni -> alumnus_profile.pk

        if user.role == CustomUser.ALUMNI and hasattr(user, 'alumnus_profile'):
            return reverse('accounts:profile_detail', kwargs={'pk': user.alumnus_profile.pk})
        
        #Student -> student_profile.pk
        if user.role == CustomUser.STUDENT and hasattr(user, 'student_profile'):
            return reverse('accounts:profile_detail', kwargs={'pk': user.student_profile.pk})

        # Fallback for other roles
        return redirect('accounts:dashboard')



class AlumnusProfileCreateView(LoginRequiredMixin, CreateView):
    model = AlumnusProfile
    form_class = AlumnusProfileForm
    template_name = 'accounts/alumnus_profile_form.html'

    def get_initial(self):
        """Pre-populate form fields with user account info."""
        initial = super().get_initial()
        initial['first_name'] = self.request.user.first_name
        initial['last_name'] = self.request.user.last_name
        initial['email'] = self.request.user.email
        return initial

    def form_valid(self, form):
        # Bind the FK before saving
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('accounts:profile_detail', kwargs={'pk': self.object.pk})



class AlumnusProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = AlumnusProfile
    form_class = AlumnusProfileForm
    template_name = 'accounts/alumnus_profile_form.html'

    def get_object(self, queryset=None):
        if self.request.user.role != self.request.user.ALUMNI:
            raise Http404("You do not have permission to edit this profile.")
        return get_object_or_404(AlumnusProfile, user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from .forms import CustomUserUpdateForm
        if self.request.POST:
            context['user_form'] = CustomUserUpdateForm(self.request.POST, instance=self.request.user)
        else:
            context['user_form'] = CustomUserUpdateForm(instance=self.request.user)
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        from .forms import CustomUserUpdateForm
        user_form = CustomUserUpdateForm(request.POST, instance=request.user)
        profile_form = self.get_form()

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            return self.form_valid(profile_form)
        else:
            return self.form_invalid(profile_form)

    def get_success_url(self):
        return reverse('accounts:profile_detail', kwargs={'pk': self.object.pk})


class StudentProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = StudentProfile
    form_class = StudentProfileForm
    template_name = 'accounts/student_profile_form.html'
    context_object_name = 'profile' #so your template can use {{ profile }}

    # success_url = reverse_lazy('accounts:profile_detail')
    def get_success_url(self):
        # 'self.object' is the updated StudentProfile instance
        return reverse('accounts:profile_detail', kwargs={'pk': self.object.pk})

    def get_object(self):
        # Return the StudentProfile instance for the logged-in user
        return self.request.user.student_profile


class ProfileDetailView(LoginRequiredMixin, DetailView):
    template_name = 'accounts/profile_detail.html'
    context_object_name = 'profile'

    def get_object(self):
        pk = self.kwargs.get('pk')
        user = self.request.user

        if user.role == CustomUser.ALUMNI:
            return get_object_or_404(AlumnusProfile, pk=pk, user=user)
        
        if user.role == CustomUser.STUDENT:
            return get_object_or_404(StudentProfile, pk=pk, user=user)
        
        #If neither, forbid access
        raise Http404("Profile not found or access forbidden.")
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['user'] = self.request.user
        return ctx
    
class MyProfileView(LoginRequiredMixin, RedirectView):
    """
    Redirects /accounts/my-profile/ -> /accounts/profile/<pk>/
    for the logged-in user.
    """
    permanent = False # 302 redirect instead of 301

    def get_redirect_url(self, *args, **kwargs):
        user = self.request.user
        #send the logged-in user to their own profile

        # pick the right profile + URL names
            #STUDENT FLOW
        if user.role == CustomUser.STUDENT:
            profile = getattr(user, 'student_profile', None)
            if profile:
                return reverse('accounts:profile_detail', kwargs={'pk': profile.pk})
            return reverse('accounts:create_student_profile')
        
            #ALUMNI FLOW
        if user.role == CustomUser.ALUMNI:
            profile = getattr(user, 'alumnus_profile', None)
            if profile:
                return reverse('accounts:profile_detail', kwargs={'pk': profile.pk})
            return reverse('accounts:create_alumni_profile')
        
        #fallback for staff/admin
        return reverse('accounts:dashboard')

class JobListView(ListView):
    model = Job
    template_name = 'accounts/job_list.html'
    context_object_name = 'jobs'
    ordering = ['-created_at']
    paginate_by = 10  # Number of jobs per page

    def get_queryset(self):
        qs =Job.objects.filter(is_approved=True)
        category_id = self.request.GET.get('category')
        location = self.request.GET.get('location')
        if category_id:
            qs = qs.filter(category__id=category_id)
        if location:
            qs = qs.filter(location__icontains=location)
        return qs
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['current_category'] = self.request.GET.get('category', '')
        context['current_location'] = self.request.GET.get('location', '')
        return context

class JobDetailView(DetailView):
    model = Job
    template_name = 'accounts/job_detail.html'
    context_object_name = 'job'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        job = self.get_object()
        user = self.request.user

        #Application state
        context['has_applied'] = False
        context['user_application'] = None
        if user.is_authenticated:
            application = job.applications.filter(applicant=user).first()
            if application:
                context['has_applied'] = True
                context['user_application'] = application

        #Related jobs: same category, exclude current job
        related_jobs = (
            Job.objects.filter(category=job.category, location=job.location)
            .exclude(pk=job.pk)
            .order_by('-created_at')[:3] #adjust ordering/limt as needed
        )
        context['related_jobs'] = related_jobs

        return context

    
class JobCreateView(LoginRequiredMixin, CreateView):
    model = Job
    form_class = JobForm
    template_name = 'accounts/job_form.html'
    
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('accounts:job_detail', kwargs={'pk': self.object.pk})

class JobApplicationCreateView(LoginRequiredMixin, CreateView):
    model = JobApplication
    form_class = JobApplicationForm
    template_name = 'accounts/job_apply.html'

    def dispatch(self, request, *args, **kwargs):
        self.job = get_object_or_404(Job, pk=kwargs['pk'])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        # Check if this user already applied for this job
        if JobApplication.objects.filter(job=self.job, applicant=self.request.user).exists():
            messages.error(self.request, "You have already applied for this job.")
            return redirect('accounts:job_detail', pk=self.job.pk)

        form.instance.applicant = self.request.user
        form.instance.job = self.job
        response = super().form_valid(form)

        # Prepare email
        subject = f"New Application for {self.job.title}"
        body = (
            f"Dear {self.job.created_by.get_full_name() or self.job.created_by.username},\n\n"
            f"{self.request.user.get_full_name() or self.request.user.username} has applied for your job posting.\n\n"
            f"Phone: {form.cleaned_data.get('phone_number')}\n"
            f"LinkedIn: {form.cleaned_data.get('linkedin_url') or 'N/A'}\n"
            f"Availability: {form.cleaned_data.get('availability_date') or 'Not specified'}\n\n"
            f"Cover Letter:\n{form.cleaned_data.get('cover_letter')}\n\n"
            f"Please log in to the system to review the full application."
        )

        email = DjangoEmailMessage(
            subject=subject,
            body=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[self.job.created_by.email],
        )

        # Attach resume
        resume_file = form.cleaned_data.get('resume')
        if resume_file:
            email.attach(
                resume_file.name,
                resume_file.read(),
                getattr(resume_file, 'content_type', 'application/octet-stream')
            )


        # Attach supporting document (single file version)
        doc = form.cleaned_data.get('supporting_document')
        if doc:
            email.attach(
                doc.name,
                doc.read(),
                getattr(doc, 'content_type', 'application/octet-stream')
            )

        email.send(fail_silently=True)

        return response

    def get_success_url(self):
        return reverse_lazy('accounts:job_detail', kwargs={'pk': self.job.pk})

class CustomUserUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
