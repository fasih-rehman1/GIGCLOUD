from django.db import models
from django.conf import settings

from bookings.models import Booking
from gigs.models import Gig


class Review(models.Model):
	gig = models.ForeignKey(Gig, on_delete=models.CASCADE, related_name="reviews")
	booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="review")
	reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="given_reviews")
	reviewed_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_reviews")
	rating = models.PositiveSmallIntegerField()
	comment = models.TextField()
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["-created_at"]

	def __str__(self):
		return f"{self.reviewed_user.username} rated {self.rating}"
