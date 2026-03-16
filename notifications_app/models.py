from django.db import models
from django.conf import settings


class Notification(models.Model):
	TYPE_INFO = "info"
	TYPE_BOOKING = "booking"
	TYPE_MESSAGE = "message"
	TYPE_REVIEW = "review"
	TYPE_CHOICES = (
		(TYPE_INFO, "Info"),
		(TYPE_BOOKING, "Booking"),
		(TYPE_MESSAGE, "Message"),
		(TYPE_REVIEW, "Review"),
	)

	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
	title = models.CharField(max_length=150)
	body = models.TextField()
	kind = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_INFO)
	is_read = models.BooleanField(default=False)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["-created_at"]

	def __str__(self):
		return f"{self.user.username}: {self.title}"
