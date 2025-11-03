from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone

class Event(models.Model):
    EVENT_TYPES = [
        ('webinar', 'Webinar'),
        ('workshop', 'Workshop'),
        ('conference', 'Conference'),
        ('social', 'Social Event'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    location = models.CharField(max_length=255, blank=True)
    is_online = models.BooleanField(default=False)
    meeting_link = models.URLField(blank=True, null=True)
    capacity = models.PositiveIntegerField(default=0)
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='events_created'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    # Payment-related fields
    is_paid = models.BooleanField(default=False)
    ticket_price = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    payment_deadline = models.DateTimeField(blank=True, null=True)

    # Optional branding
    banner = models.ImageField(upload_to='event_banners/', blank=True, null=True)
    ticket_template = models.FileField(upload_to='ticket_templates/', blank=True, null=True)

    class Meta:
        ordering = ['start_time']

    def __str__(self):
        return self.title
    
    def clean(self):
        """Enforce rules for paid events."""
        if self.is_paid:
            if not self.ticket_price:
                raise ValidationError({'ticket_price': 'Ticket price is required for paid events.'})
            if self.ticket_price <= 0:
                raise ValidationError({'ticket_price': 'Ticket price must be greater than zero.'})
            if not self.payment_deadline:
                raise ValidationError({'payment_deadline': 'Payment deadline is required for paid events.'})
            if self.payment_deadline and self.payment_deadline < timezone.now():
                raise ValidationError({'payment_deadline': 'Payment deadline cannot be in the past.'})

    def save(self, *args, **kwargs):
        # Always run full validation before saving
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def is_payment_open(self):
        """
        Returns True if:
        - The event is paid
        - The payment deadline is in the future
        - The event hasn't started yet
        """
        if not self.is_paid:
            return False
        if not self.payment_deadline:
            return False
        now = timezone.now()
        return self.payment_deadline > now and self.start_time > now


class Ticket(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Payment'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ]

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='tickets')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tickets')
    joined_at = models.DateTimeField(auto_now_add=True)

    # Payment tracking
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    transaction_id = models.CharField(max_length=100, blank=True, null=True)  # MTN MoMo reference
    amount_paid = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    paid_at = models.DateTimeField(blank=True, null=True)

    # Ticket file
    ticket_file = models.FileField(upload_to='tickets/%Y/%m/%d/', blank=True, null=True)

    ticket = models.OneToOneField(
        "events.Ticket",
        on_delete=models.CASCADE,
        related_name="payment",
        null=True,
        blank=True,
    )
    class Meta:
        unique_together = ('event', 'user')
        ordering = ['-joined_at']

    def __str__(self):
        return f"{self.user.username} → {self.event.title} ({self.status})"
