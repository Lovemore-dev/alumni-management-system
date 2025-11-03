from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, RedirectView, View, FormView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.contrib.messages import get_messages
from django.db.models import Prefetch
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.http import HttpResponse
from django.template.loader import render_to_string
from .forms import EventForm, PhoneNumberForm

import qrcode
import io
import base64
import time

from xhtml2pdf import pisa

from .models import Event, Ticket
from payments.models import Payment
from payments.momo import MoMoService



@login_required
def event_list(request):
    events = Event.objects.all()
    joined_ids = Ticket.objects.filter(
        user=request.user
    ).values_list('event_id', flat=True)

    return render(
        request,
        'events/event_list.html',
        {
            'events': events,
            'user_joined_event_ids': set(joined_ids),
        }
    )


class EventListView(ListView):
    model = Event
    template_name = 'events/event_list.html'
    context_object_name = 'events'
    ordering = ['-start_time']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_authenticated:
            qs = qs.prefetch_related(
                Prefetch(
                    'tickets',
                    queryset=Ticket.objects.filter(user=self.request.user),
                    to_attr='user_tickets'
                )
            )
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            joined_ids = Ticket.objects.filter(
                user=self.request.user
            ).values_list('event_id', flat=True)
            context['user_joined_event_ids'] = set(joined_ids)
        else:
            context['user_joined_event_ids'] = set()

            # Add spots_left to each event
        for event in context['events']:
            if event.capacity > 0:
                event.spots_left = event.capacity - event.tickets.count()
            else:
                event.spots_left = None
        return context



class EventCreateView(LoginRequiredMixin, CreateView):
    model = Event
    form_class = EventForm
    template_name = 'events/event_form.html'
    success_url = reverse_lazy('events:list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)



class EventDetailView(DetailView):
    model = Event
    template_name = "events/event_detail.html"
    context_object_name = "event"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        event = self.get_object()
        user = self.request.user

        # Track joined events for this user
        if user.is_authenticated:
            joined_ids = Ticket.objects.filter(
                user=user
            ).values_list("event_id", flat=True)
            context["user_joined_event_ids"] = set(joined_ids)
        else:
            context["user_joined_event_ids"] = set()

        # Add spots_left for this event
        if event.capacity > 0:
            event.spots_left = event.capacity - event.tickets.count()
        else:
            event.spots_left = None

        
        # Related events: same month, exclude current
        related = Event.objects.filter(
            start_time__year=event.start_time.year,
            start_time__month=event.start_time.month
        ).exclude(pk=event.pk)[:3]

        context["related_events"] = related

        return context



class JoinEventView(LoginRequiredMixin, RedirectView):
    permanent = False

    def get_redirect_url(self, *args, **kwargs):
        event = get_object_or_404(Event, pk=kwargs['pk'])

        # 🚫 Block if payment is closed for paid events
        if event.is_paid and not event.is_payment_open:
            messages.error(self.request, "Ticket sales for this event are closed.")
            return reverse_lazy('events:list')

        ticket, created = Ticket.objects.get_or_create(
            event=event,
            user=self.request.user,
            defaults={'status': 'paid' if not event.is_paid else 'pending'}
        )

        if created and event.is_paid:
            # Instead of initiating payment here, send them to phone number form
            return reverse_lazy('events:enter_phone', kwargs={'ticket_id': ticket.id})

        if created and not event.is_paid:
            messages.success(self.request, f"You've joined '{event.title}'!")
        else:
            if ticket.status == 'paid':
                messages.info(self.request, f"You're already registered for '{event.title}'.")
            else:
                messages.info(self.request, f"Payment pending for '{event.title}'.")
                payment = Payment.objects.filter(reference_id=ticket.transaction_id).first()
                if payment:
                    return reverse_lazy('payment_status', kwargs={'pk': payment.pk})

        return reverse_lazy('events:list')
    
from django.urls import reverse

class EnterPhoneNumberView(LoginRequiredMixin, FormView):
    template_name = 'events/enter_phone.html'
    form_class = PhoneNumberForm  # has phone_number field

    def form_valid(self, form):
        ticket = get_object_or_404(Ticket, id=self.kwargs['ticket_id'], user=self.request.user)
        event = ticket.event
        phone = form.cleaned_data['phone_number']
        ref = f"TIC{int(time.time())}"

        # Create a pending payment record up front
        payment = Payment.objects.create(
            payment_type='ticket',
            amount=event.ticket_price,
            currency='EUR',  # consider UGX if using MTN MoMo in Uganda
            phone_number=phone,
            reference_id=ref,
            status='pending'
        )

        try:
            res = MoMoService.request_payment(
                amount=event.ticket_price,
                currency="EUR",
                txt_ref=ref,
                phone_number=phone,
                message=f"Ticket for {event.title}"
            )
        except Exception as e:
            payment.status = "failed"
            payment.reason = f"Exception: {e}"
            payment.save()
            messages.error(self.request, "We couldn’t initiate the payment. Please try again.")
            return redirect('events:list')

        # Safely read response
        status_code = res.get("status")
        message = res.get("message") or res.get("detail") or res.get("response") or "No message provided"

        if status_code == 202:
            # Initiation accepted by gateway
            ticket.transaction_id = ref
            ticket.status = 'pending'  # mark pending until callback confirms
            ticket.save()

            payment.status = "initiated"
            payment.reason = str(message)
            payment.save()

            # Redirect using reference_id (keep consistent with view signature)
            return redirect('payment_status', reference_id=payment.reference_id)
        else:
            # Initiation rejected or unexpected
            payment.status = "failed"
            payment.reason = str(message)
            payment.save()
            messages.error(self.request, f"Payment initiation failed: {message}")
            return redirect('events:list')

@login_required
def payment_status(request, reference_id):
    payment = get_object_or_404(Payment, reference_id=reference_id)
    return render(request, "events/payment_status.html", {"payment": payment})



@login_required
def download_ticket(request, pk):
    ticket = get_object_or_404(Ticket, event_id=pk, user=request.user)

    if ticket.status != 'paid':
        return HttpResponse("Payment required before downloading ticket.", status=403)

    # Generate QR code
    qr = qrcode.make(f"{ticket.id}-{ticket.event.id}-{ticket.user.id}")
    buffer = io.BytesIO()
    qr.save(buffer, format="PNG")
    buffer.seek(0)
    qr_data = base64.b64encode(buffer.read()).decode()

    # Render HTML ticket template
    html_string = render_to_string("events/ticket_pdf.html", {
        "ticket": ticket,
        "qr_data": qr_data,
    })

    # Convert HTML to PDF
    pdf_buf = io.BytesIO()
    pisa_status = pisa.CreatePDF(html_string, dest=pdf_buf)
    if pisa_status.err:
        return HttpResponse("Error generating PDF", status=500)

    pdf_buf.seek(0)
    response = HttpResponse(pdf_buf, content_type="application/pdf")
    name = f"ticket_{ticket.event.id}_{ticket.user.username}.pdf"
    response["Content-Disposition"] = f'attachment; filename="{name}"'
    return response
