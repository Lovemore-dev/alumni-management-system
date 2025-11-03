from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from requests import RequestException

from payments.models import Payment
from payments.momo import MoMoService
from events.models import Ticket

import time


def initiate_payment(request, payment_type, template_name, success_message, ticket=None):
    """
    Generic helper for initiating a payment.
    """
    if request.method == "POST":
        amount = request.POST.get("amount")
        phone = request.POST.get("phone_number")
        ref = f"{payment_type[:3].upper()}{int(time.time())}"

        # ✅ Create Payment and link to Ticket if provided
        payment = Payment.objects.create(
            payment_type=payment_type,
            amount=amount,
            currency="EUR",
            phone_number=phone,
            reference_id=ref,
            status="pending",
            ticket=ticket,
        )

        # If this is a ticket, store the transaction ID on the ticket
        if ticket:
            ticket.transaction_id = ref
            ticket.save()

        res = MoMoService.request_payment(
            amount=amount,
            currency="EUR",
            txt_ref=ref,
            phone_number=phone,
            message=success_message,
        )

        if res["status"] == 202:
            return redirect("payment_status", reference_id=payment.reference_id)
        else:
            payment.status = "failed"
            payment.reason = str(res["response"])
            payment.save()
            return render(request, "payments/payment_failed.html", {"payment": payment})

    return render(request, template_name)


def donate_view(request):
    return initiate_payment(
        request,
        payment_type="donation",
        template_name="payments/donate.html",
        success_message="Donation",
    )


def buy_ticket_view(request):
    # In your real flow, you’d already have a Ticket created for the user/event
    # For simplicity, assume you pass it in or fetch it here
    ticket = None
    return initiate_payment(
        request,
        payment_type="ticket",
        template_name="payments/buy_ticket.html",
        success_message="Ticket Purchase",
        ticket=ticket,
    )


@login_required
def payment_status_view(request, reference_id):
    payment = get_object_or_404(Payment, reference_id=reference_id)
    ticket = getattr(payment, "ticket", None)

    # Verify payment with MTN MoMo sandbox
    try:
        payment_status = MoMoService.verify_payment(payment.reference_id, presentation_mode=True)
    except RequestException as e:
        payment_status = {"status": "failed", "reason": f"Payment provider unreachable: {e}"}
    except Exception as e:
        payment_status = {"status": "failed", "reason": str(e)}

    status = payment_status.get("status", "").upper()

    if status == "SUCCESSFUL":
        payment.mark_as_paid()  # ✅ updates both Payment and Ticket
        ticket = getattr(payment, "ticket", None)

        if ticket:
            return redirect("events:download_ticket", pk=ticket.event.id)

    elif status == "FAILED":
        payment.status = "failed"
        payment.reason = payment_status.get("reason")
        payment.save()

    else:
        payment.status = "pending"
        payment.save()

    return render(
        request,
        "payments/payment_status.html",
        {
            "payment": payment,
            "status_data": payment_status,
            "ticket": ticket,
        },
    )
