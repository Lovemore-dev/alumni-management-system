from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .forms import  MentorProfileForm
from .models import MentorProfile, MentorRequest
from user_profiles.models import UserProfile
from django.http import HttpResponseForbidden
from django.db.models import Q
from .utils import get_requests_for_dashboard
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import ExpertiseArea
from django.views.decorators.http import require_POST
from django.http import JsonResponse


def index(request):
    """
    Smart router
    - Not logged in: show public directory
    - Logged in and already a mentor: dashboard
    - Logged in, eligible but no profile: create profile
    - Logged in, not eligible: directory with info message
    """
    if not request.user.is_authenticated:
        return redirect('mentors:mentor_directory')
    
    has_profile = MentorProfile.objects.filter(user=request.user).exists()
    if has_profile:
        return redirect('mentors:mentor_dashboard')
    
    #No mentor profile yet
    profile = UserProfile.objects.filter(user=request.user).first()
    if profile:
        if profile.can_be_mentor:
            return redirect('mentors:register')
        else:
            #Student or ineligible alumni
            return redirect('mentors:mentor_directory')
    #Fall back if no profile at all
    return redirect('mentors:mentor_directory')



@login_required
def mentorship_page(request):
    mentor = MentorProfile.objects.filter(user=request.user).first()
    if not mentor:
        messages.error(request, "Only mentors can view the mentorship page.")
        return redirect('mentors:mentor_directory')  # neutral safe page

    requests_by_status = get_requests_for_dashboard(mentor)
    approved_mentees = requests_by_status.get('approved', [])

    return render(request, "mentors/mentorship_page.html", {
        "mentor": mentor,
        "approved_mentees": approved_mentees,
    })


@login_required
def become_mentor(request):
    #Guard: prevent duplicate profile creation
    if MentorProfile.objects.filter(user=request.user).exists():
        messages.info(request, "You already have a mentor profile.")
        return redirect('mentors:mentor_dashboard')
    
    #Eligibility check
    profile = UserProfile.objects.filter(user=request.user).first()
    if not profile or not profile.can_be_mentor:
        return HttpResponseForbidden("Mentor registration is only for approved users")
    
    if request.method == 'POST':
        form = MentorProfileForm(request.POST)
        if form.is_valid():
            mentor = form.save(commit=False)
            mentor.user = request.user
            mentor.save()
            form.save_m2m()
            return redirect('mentors:mentor_dashboard') #create this url later
    else:
        form = MentorProfileForm()
    return render(request, 'mentors/register.html', {'form':form})


@login_required
def mentor_dashboard(request):
    #Minimal stub; expand with request, stats, etc
    mentor = MentorProfile.objects.filter(user=request.user).first()
    if not mentor:
        messages.error(request, "You don't have a mentor profile. ")
        return redirect('mentors:index')
    
    pending_requests = mentor.mentorship_requests_received.filter(
        status="pending"
    ).select_related('student').order_by('-submitted_at')

    requests_by_status = get_requests_for_dashboard(mentor)

    return render(request, 'mentors/dashboard.html', {
        'mentor': mentor,
        'pending_requests': requests_by_status['pending'],
        'approved_mentees': requests_by_status['approved'],
        'rejected_requests': requests_by_status['rejected'],  # optional
    })
def mentor_directory(request):
    query = request.GET.get('q', '').strip()
    mentors = (MentorProfile.objects
                .filter(available=True)
                .select_related('user')
                .prefetch_related('expertise'))
    if query:
        mentors = mentors.filter(
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(user__username__icontains=query) |
            Q(expertise__name__icontains=query)
        ).distinct()
    #Build a dict of mentor_id -> request_status for the current user
    request_status_map = {
        mr.mentor_id: {"status": mr.status, "id": mr.id}
        for mr in MentorRequest.objects.filter(student=request.user)
    }
    return render(request, 'mentors/directory.html', {
        'mentors':mentors,
        'request_status_map':request_status_map,
        })


from django.utils import timezone
from datetime import timedelta

@login_required
def request_mentorship(request, mentor_id):
    mentor = get_object_or_404(MentorProfile, id=mentor_id)

    if request.method != "POST":
        return redirect("mentors:mentor_directory")

    if mentor.user == request.user:
        messages.error(request, "You cannot request mentorship from yourself.")
        return redirect("mentors:mentor_directory")

    cooldown_period = timedelta(seconds=10)
    existing_request = MentorRequest.objects.filter(student=request.user, mentor=mentor).first()

    if existing_request:
        if existing_request.status == "rejected":
            # enforce cooldown
            if existing_request.updated_at >= timezone.now() - cooldown_period:
                messages.warning(request, "Please wait a few seconds before requesting again.")
            else:
                existing_request.status = "pending"
                existing_request.save()
                messages.success(request, f"Mentorship request re‑sent to {mentor.user.get_full_name()}.")
        else:
            messages.info(request, "You already have an active request with this mentor.")
    else:
        MentorRequest.objects.create(student=request.user, mentor=mentor)
        messages.success(request, f"Mentorship request sent to {mentor.user.get_full_name()}.")

    return redirect("mentors:mentor_directory")


@login_required
@require_POST
def update_request_status(request, request_id):
    mentor_request = get_object_or_404(MentorRequest, id=request_id)

    # Ensure logged-in mentor owns this request
    if mentor_request.mentor.user != request.user:
        messages.error(request, "You are not authorized to modify this request.")
        return redirect('mentors:mentor_dashboard')

    new_status = request.POST.get('status')
    if new_status not in dict(MentorRequest.STATUS_CHOICES):
        messages.error(request, "Invalid status.")
    else:
        mentor_request.status = new_status
        mentor_request.save()
        messages.success(
            request,
            f"Request from {mentor_request.student.get_full_name() or mentor_request.student.username} marked as {new_status}."
        )

    return redirect('mentors:mentor_dashboard')




@csrf_exempt  # or use @login_required + proper CSRF handling
def add_expertise(request):
    if request.method == "POST":
        name = request.POST.get("name")
        if name:
            exp, created = ExpertiseArea.objects.get_or_create(name=name.strip())
            return JsonResponse({"id": exp.id, "name": exp.name, "created": created})
    return JsonResponse({"error": "Invalid request"}, status=400)


@login_required
@require_POST
def toggle_availability(request):
    mentor = MentorProfile.objects.filter(user=request.user).first()
    if not mentor:
        return JsonResponse({"error": "No mentor profile"}, status=400)

    mentor.available = not mentor.available
    mentor.save()
    return JsonResponse({"available": mentor.available})
