from django.db import models
from django.conf import settings


class FreelancerProfile(models.Model):
	user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="freelancer_profile")
	full_name = models.CharField(max_length=150)
	headline = models.CharField(max_length=220, blank=True)
	bio = models.TextField()
	location = models.CharField(max_length=100, blank=True)
	profile_image = models.ImageField(upload_to="profiles/images/", blank=True, null=True)
	resume_pdf = models.FileField(upload_to="profiles/resumes/", blank=True, null=True)
	website_url = models.URLField(blank=True)
	github_url = models.URLField(blank=True)
	linkedin_url = models.URLField(blank=True)
	education = models.TextField(blank=True)
	experience = models.TextField(blank=True)
	certifications = models.TextField(blank=True)
	skills_summary = models.TextField(blank=True)
	hourly_rate = models.DecimalField(max_digits=8, decimal_places=2, default=0)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return f"{self.full_name} ({self.user.username})"
