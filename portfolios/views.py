from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import DetailView, ListView, UpdateView

from .forms import FreelancerProfileForm
from .models import FreelancerProfile


class FreelancerProfileUpdateView(LoginRequiredMixin, UpdateView):
	template_name = "portfolios/profile_form.html"
	form_class = FreelancerProfileForm
	success_url = reverse_lazy("core:dashboard")

	def get_object(self, queryset=None):
		profile, _ = FreelancerProfile.objects.get_or_create(
			user=self.request.user,
			defaults={
				"full_name": self.request.user.get_full_name() or self.request.user.username,
				"bio": "Tell clients about your skills and experience.",
			},
		)
		return profile


class FreelancerProfileListView(ListView):
	template_name = "portfolios/profile_list.html"
	model = FreelancerProfile
	context_object_name = "profiles"
	paginate_by = 10


class FreelancerProfileDetailView(DetailView):
	template_name = "portfolios/profile_detail.html"
	model = FreelancerProfile
	context_object_name = "profile"

	def get_object(self, queryset=None):
		return get_object_or_404(
			FreelancerProfile.objects.select_related("user"),
			pk=self.kwargs["pk"],
		)
