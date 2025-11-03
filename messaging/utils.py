from .models import Message

def send_user_message(sender, recipient, content, mentorship_request=None):
    """
    Creates a new message and returns the created object.
    """
    return Message.objects.create(
        sender=sender, 
        recipient=recipient, 
        content=content,
        mentorship_request=mentorship_request
        )
