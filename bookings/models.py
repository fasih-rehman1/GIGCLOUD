from django.db import models
from django.conf import settings

from chatbox.models import Conversation
from gigs.models import Gig


class Booking(models.Model):
	STATUS_NEGOTIATING = "negotiating"
	STATUS_ACCEPTED = "accepted"
	STATUS_IN_PROGRESS = "in_progress"
	STATUS_SUBMITTED = "submitted"
	STATUS_RELEASED = "released"
	STATUS_CANCELLED = "cancelled"
	STATUS_CHOICES = (
		(STATUS_NEGOTIATING, "Negotiating"),
		(STATUS_ACCEPTED, "Accepted"),
		(STATUS_IN_PROGRESS, "In Progress"),
		(STATUS_SUBMITTED, "Work Submitted"),
		(STATUS_RELEASED, "Released / Completed"),
		(STATUS_CANCELLED, "Cancelled"),
	)

	gig = models.ForeignKey(Gig, on_delete=models.CASCADE, related_name="bookings")
	conversation = models.OneToOneField(Conversation, on_delete=models.CASCADE, related_name="booking")
	client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="client_bookings")
	freelancer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="freelancer_bookings")
	proposed_rate = models.DecimalField(max_digits=8, decimal_places=2)
	final_rate = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
	hours = models.PositiveIntegerField(default=1)
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEGOTIATING)
	created_at = models.DateTimeField(auto_now_add=True)
	accepted_at = models.DateTimeField(blank=True, null=True)
	released_at = models.DateTimeField(blank=True, null=True)

	class Meta:
		ordering = ["-created_at"]

	@property
	def total_amount(self):
		applied_rate = self.final_rate if self.final_rate is not None else self.proposed_rate
		return applied_rate * self.hours

	def __str__(self):
		return f"{self.gig.title} booking ({self.status})"
