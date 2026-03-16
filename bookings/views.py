from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views import View
from django.views.generic import ListView

from chatbox.models import Conversation, Message
from notifications_app.models import Notification
from notifications_app.utils import create_notification

from .forms import BookingProposalForm
from .models import Booking


class BookingListView(LoginRequiredMixin, ListView):
	template_name = "bookings/booking_list.html"
	context_object_name = "bookings"

	def get_queryset(self):
		return Booking.objects.filter(client=self.request.user) | Booking.objects.filter(freelancer=self.request.user)


class BookingProposalCreateView(LoginRequiredMixin, View):
	def post(self, request, conversation_id):
		conversation = get_object_or_404(Conversation, pk=conversation_id)
		if request.user not in (conversation.client, conversation.freelancer):
			return HttpResponseForbidden("Not allowed")

		form = BookingProposalForm(request.POST)
		if not form.is_valid():
			return redirect("chatbox:room", pk=conversation.id)

		booking, _ = Booking.objects.get_or_create(
			conversation=conversation,
			defaults={
				"gig": conversation.gig,
				"client": conversation.client,
				"freelancer": conversation.freelancer,
				"proposed_rate": form.cleaned_data["proposed_rate"],
				"hours": form.cleaned_data["hours"],
				"status": Booking.STATUS_NEGOTIATING,
			},
		)
		booking.proposed_rate = form.cleaned_data["proposed_rate"]
		booking.hours = form.cleaned_data["hours"]
		booking.status = Booking.STATUS_NEGOTIATING
		booking.save()

		note = form.cleaned_data.get("note") or "Booking proposal sent."
		Message.objects.create(
			conversation=conversation,
			sender=request.user,
			content=f"Booking proposal: ${booking.proposed_rate}/hour for {booking.hours} hours. {note}",
			offer_rate=booking.proposed_rate,
		)

		receiver = conversation.freelancer if request.user == conversation.client else conversation.client
		create_notification(
			receiver,
			"New booking proposal",
			f"A booking proposal was sent for gig '{conversation.gig.title}'.",
			kind=Notification.TYPE_BOOKING,
		)
		return redirect("chatbox:room", pk=conversation.id)


class BookingRespondView(LoginRequiredMixin, View):
	def post(self, request, pk):
		booking = get_object_or_404(Booking, pk=pk)
		action = request.POST.get("action")
		if request.user != booking.freelancer:
			return HttpResponseForbidden("Only freelancer can accept or counter.")
		if booking.status in {Booking.STATUS_RELEASED, Booking.STATUS_CANCELLED, Booking.STATUS_SUBMITTED}:
			return redirect("chatbox:room", pk=booking.conversation_id)

		if action == "accept":
			booking.final_rate = booking.proposed_rate
			booking.status = Booking.STATUS_ACCEPTED
			booking.accepted_at = timezone.now()
			booking.gig.is_booked = True
			booking.gig.save(update_fields=["is_booked"])
			message_text = f"Freelancer accepted at ${booking.final_rate}/hour."
		elif action == "counter":
			counter_rate = request.POST.get("counter_rate")
			if counter_rate:
				booking.proposed_rate = counter_rate
				booking.status = Booking.STATUS_NEGOTIATING
				booking.save(update_fields=["proposed_rate", "status"])
			message_text = f"Freelancer counter-offered at ${booking.proposed_rate}/hour."
		else:
			booking.status = Booking.STATUS_CANCELLED
			message_text = "Booking was declined by freelancer."

		booking.save()
		Message.objects.create(conversation=booking.conversation, sender=request.user, content=message_text)
		create_notification(
			booking.client,
			"Booking updated",
			f"Booking status is now: {booking.get_status_display()}",
			kind=Notification.TYPE_BOOKING,
		)
		return redirect("chatbox:room", pk=booking.conversation_id)


class BookingSubmitWorkView(LoginRequiredMixin, View):
	def post(self, request, pk):
		booking = get_object_or_404(Booking, pk=pk, freelancer=request.user)
		if booking.status not in {Booking.STATUS_ACCEPTED, Booking.STATUS_IN_PROGRESS}:
			return redirect("chatbox:room", pk=booking.conversation_id)
		booking.status = Booking.STATUS_SUBMITTED
		booking.save(update_fields=["status"])
		Message.objects.create(
			conversation=booking.conversation,
			sender=request.user,
			content="Work submitted. Please review and release when satisfied.",
		)
		create_notification(
			booking.client,
			"Work submitted",
			f"Freelancer submitted work for '{booking.gig.title}'.",
			kind=Notification.TYPE_BOOKING,
		)
		return redirect("chatbox:room", pk=booking.conversation_id)


class BookingReleaseView(LoginRequiredMixin, View):
	def post(self, request, pk):
		booking = get_object_or_404(Booking, pk=pk, client=request.user)
		if booking.status != Booking.STATUS_SUBMITTED:
			return redirect("chatbox:room", pk=booking.conversation_id)
		booking.status = Booking.STATUS_RELEASED
		booking.released_at = timezone.now()
		booking.save(update_fields=["status", "released_at"])
		booking.gig.is_booked = False
		booking.gig.save(update_fields=["is_booked"])
		Message.objects.create(
			conversation=booking.conversation,
			sender=request.user,
			content="Work approved and released. Thank you.",
		)
		create_notification(
			booking.freelancer,
			"Work released",
			f"Client marked booking complete for '{booking.gig.title}'.",
			kind=Notification.TYPE_BOOKING,
		)
		return redirect("chatbox:room", pk=booking.conversation_id)
