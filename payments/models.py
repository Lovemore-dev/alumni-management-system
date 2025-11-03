import uuid
from django.db import models
from django.utils import timezone

class Payment(models.Model):
    PAYMENT_TYPE_CHOICES = [
        ('donation', 'Donation'),
        ('ticket', 'Ticket Purchase'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),       # 🔄 align with your flow instead of "successful"
        ('failed', 'Failed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPE_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='EUR')
    phone_number = models.CharField(max_length=15)
    reference_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    reason = models.TextField(blank=True, null=True)

    # ✅ Add these
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def mark_as_paid(self):
        """Convenience method to mark payment as paid and sync ticket."""
        self.status = "paid"
        self.amount_paid = self.amount
        self.paid_at = timezone.now()
        self.save()

        # If linked to a ticket, update it too
        if hasattr(self, "ticket"):
            self.ticket.status = "paid"
            self.ticket.amount_paid =self.amount
            self.ticket.paid_at = self.paid_at
            self.ticket.transaction_id = self.reference_id
            self.ticket.save()

    def __str__(self):
        return f"{self.payment_type} - {self.amount} {self.currency} ({self.status})"
