from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import UserProfile

@login_required
def profile_dashboard(request):
    profile = UserProfile.objects.filter(user=request.user).first()
    return render(request, "user_profiles/dashboard.html", {"profile": profile})

def profile_detail(request, user_id):
    profile = get_object_or_404(UserProfile, user__id=user_id)
    return render(request, "user_profiles/detail.html", {"profile": profile})

