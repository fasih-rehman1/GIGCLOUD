from django.db import models
from django.conf import settings


class Gig(models.Model):
	CATEGORY_CHOICES = (
		("web", "Web Development"),
		("mobile", "Mobile Development"),
		("design", "Graphic Design"),
		("writing", "Content Writing"),
		("data", "Data Science"),
		("other", "Other"),
	)

	owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="gigs")
	title = models.CharField(max_length=180)
	description = models.TextField()
	category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
	skill_tags = models.CharField(max_length=255, help_text="Comma separated skills")
	project_url = models.URLField(blank=True)
	external_image_url = models.URLField(blank=True)
	apk_url = models.URLField(blank=True)
	demo_url = models.URLField(blank=True)
	price_per_hour = models.DecimalField(max_digits=8, decimal_places=2)
	delivery_time_days = models.PositiveIntegerField(default=3)
	image = models.ImageField(upload_to="gigs/images/", blank=True, null=True)
	is_active = models.BooleanField(default=True)
	is_booked = models.BooleanField(default=False)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ["-created_at"]

	def __str__(self):
		return self.title
