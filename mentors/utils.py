# mentors/utils.py
def get_requests_for_dashboard(mentor_profile):
    base_qs = mentor_profile.mentorship_requests_received.select_related('student') \
        .order_by('-submitted_at')

    return {
        'pending': base_qs.filter(status='pending'),
        'approved': base_qs.filter(status='approved'),
        'rejected': base_qs.filter(status='rejected'),
    }
