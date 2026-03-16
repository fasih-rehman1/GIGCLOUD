from django.db import models
from django.conf import settings

from gigs.models import Gig


class Conversation(models.Model):
	gig = models.ForeignKey(Gig, on_delete=models.CASCADE, related_name="conversations")
	client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="client_conversations")
	freelancer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="freelancer_conversations")
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		unique_together = ("gig", "client", "freelancer")
		ordering = ["-updated_at"]

	def __str__(self):
		return f"{self.gig.title}: {self.client.username} <> {self.freelancer.username}"


class Message(models.Model):
	conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
	sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_messages")
	content = models.TextField()
	offer_rate = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
	is_read = models.BooleanField(default=False)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["created_at"]

	def __str__(self):
		return f"{self.sender.username}: {self.content[:30]}"
