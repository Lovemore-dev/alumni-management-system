from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .forms import SuccessStoryForm
from .models import SuccessStory, ModerationStatus
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.template.loader import render_to_string

@login_required
def submit_success_story(request):
    if request.method == 'POST':
        form = SuccessStoryForm(request.POST)
        if form.is_valid():
            story = form.save(commit=False)
            story.user = request.user
            story.status = ModerationStatus.SUBMITTED
            story.save()
            messages.success(request, "Thank you! Your story was submitted and is awaiting approval.")
            return redirect('stories:success_story_thanks')
    else:
        form = SuccessStoryForm()
    return render(request, 'stories/success_story_form.html', {'form': form})

def success_story_thanks(request):
    return render(request, 'stories/success_story_thanks.html')

def success_story_list(request):
    story_list = SuccessStory.objects.filter(
        status=ModerationStatus.APPROVED
    ).order_by('-published_at', '-submitted_at')

    paginator = Paginator(story_list, 6)  # 6 stories per page
    page_number = request.GET.get('page')
    stories = paginator.get_page(page_number)

    # If it's an AJAX request, return only the grid HTML
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        html = render_to_string(
            'stories/story_grid.html',  # partial template
            {'stories': stories},
            request=request
        )
        return JsonResponse({'html': html})

    # Otherwise, render the full page
    return render(request, 'stories/success_story_list.html', {'stories': stories})

def story_detail(request,pk):
    story = get_object_or_404(
        SuccessStory,
        pk=pk,
        status=ModerationStatus.APPROVED
    )
    return render(request,'stories/story_detail.html',{'story':story})
