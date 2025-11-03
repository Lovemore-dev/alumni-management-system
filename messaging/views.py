from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from .models import Message
from .forms import NewConversationForm
from .utils import send_user_message
from mentors.models import MentorRequest
from django.http import HttpResponseForbidden
from django.db.models import Q





User = get_user_model()

@login_required
def new_conversation(request):
    if request.method == 'POST':
        form = NewConversationForm(request.POST, user=request.user)
        if form.is_valid():
            recipient = form.cleaned_data['recipient']
            content = form.cleaned_data['content']
            send_user_message(request.user, recipient, content)
            return redirect('messaging:chat_history', user_id=recipient.id)
    else:
        form = NewConversationForm(user=request.user)
    return render(request, 'messaging/new_conversation.html', {'form': form})

@login_required
def inbox(request):
    conversations = {}
    messages = Message.objects.filter(
        recipient=request.user,
        mentorship_request__isnull=True
    ).select_related('sender')

    for msg in messages:
        conversations.setdefault(msg.sender, []).append(msg)

    return render(request, "messaging/inbox.html", {
        "conversations": conversations
    })


@login_required
def mentorship_inbox(request):
    mentorships = MentorRequest.objects.filter(
        status='approved'
    ).filter(
        Q(mentor__user=request.user) | Q(student=request.user)
    )

    # Get messages tied to those mentorships
    mentor_messages = Message.objects.filter(
        mentorship_request__in=mentorships
    ).order_by('timestamp')

    return render(request, "messaging/mentorship_inbox.html", {
        "mentorships": mentorships,
        "mentor_messages": mentor_messages
    })


@login_required
def chat_history(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    chat = Message.objects.filter(
        sender__in=[request.user, other_user],
        recipient__in=[request.user, other_user]
    ).order_by('timestamp')

    # Mark unread messages from other_user as read
    chat.filter(recipient=request.user, read=False).update(read=True)

    return render(request, "messaging/chat_history.html", {
        "other_user": other_user,
        "chat": chat
    })

@login_required
def send_message(request, user_id):
    recipient = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            send_user_message(request.user, recipient, content)
        return redirect('messaging:chat_history', user_id=recipient.id)
    return redirect('messaging:chat_history', user_id=recipient.id)


@login_required
def mentorship_chat(request, request_id):
    mr = get_object_or_404(MentorRequest, id=request_id, status='approved')

    # Only allow the two parties
    if request.user not in [mr.student, mr.mentor.user]:
        return HttpResponseForbidden("Not part of this mentorship.")

    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            other_party = mr.student if request.user == mr.mentor.user else mr.mentor.user
            send_user_message(
                sender=request.user,
                recipient=other_party,
                content=content,
                mentorship_request=mr
            )
        return redirect('messaging:mentorship_chat', request_id=mr.id)

    messages = Message.objects.filter(mentorship_request=mr)
    return render(request, 'messaging/mentorship_chat.html', {
        'mentor_request': mr,
        'messages': messages
    })


from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.utils import timezone

@login_required
def fetch_messages(request, req_id):
    mr = get_object_or_404(MentorRequest, id=req_id)

    # Only allow mentor or student to see
    if request.user not in [mr.student, mr.mentor.user]:
        return JsonResponse({"error": "Unauthorized"}, status=403)

    msgs = mr.messages.order_by("timestamp")
    data = [
        {
            "id": m.id,
            "sender": m.sender.get_full_name() or m.sender.username,
            "is_self": m.sender == request.user,
            "content": m.content,
            "timestamp": m.timestamp.strftime("%b %d, %Y %H:%M"),
        }
        for m in msgs
    ]
    return JsonResponse({"messages": data})
