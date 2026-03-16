from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
	ROLE_FREELANCER = "freelancer"
	ROLE_CLIENT = "client"
	ROLE_CHOICES = (
		(ROLE_FREELANCER, "Freelancer"),
		(ROLE_CLIENT, "Client"),
	)

	email = models.EmailField(unique=True)
	role = models.CharField(max_length=20, choices=ROLE_CHOICES)
	is_verified = models.BooleanField(default=False)
	phone_number = models.CharField(max_length=20, blank=True)

	def __str__(self):
		return f"{self.username} ({self.role})"

	@property
	def is_freelancer(self):
		return self.role == self.ROLE_FREELANCER

	@property
	def is_client(self):
		return self.role == self.ROLE_CLIENT
