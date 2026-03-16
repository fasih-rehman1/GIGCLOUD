from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.core.mail import send_mail
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import ContactFreelancerForm, GigForm
from .models import Gig


class GigListView(ListView):
	template_name = "gigs/gig_list.html"
	context_object_name = "gigs"
	paginate_by = 12

	def get_queryset(self):
		query = self.request.GET.get("q", "").strip()
		queryset = Gig.objects.filter(is_active=True)
		if query:
			queryset = queryset.filter(
				Q(title__icontains=query)
				| Q(description__icontains=query)
				| Q(skill_tags__icontains=query)
				| Q(category__icontains=query)
			)
		return queryset.select_related("owner")


class GigDetailView(DetailView):
	template_name = "gigs/gig_detail.html"
	model = Gig
	context_object_name = "gig"


class FreelancerOnlyMixin(LoginRequiredMixin, UserPassesTestMixin):
	def test_func(self):
		return self.request.user.is_freelancer


class GigCreateView(FreelancerOnlyMixin, CreateView):
	template_name = "gigs/gig_form.html"
	form_class = GigForm
	success_url = reverse_lazy("gigs:my")

	def form_valid(self, form):
		form.instance.owner = self.request.user
		return super().form_valid(form)


class GigUpdateView(FreelancerOnlyMixin, UpdateView):
	template_name = "gigs/gig_form.html"
	form_class = GigForm
	model = Gig
	success_url = reverse_lazy("gigs:my")

	def get_queryset(self):
		return Gig.objects.filter(owner=self.request.user)


class MyGigListView(FreelancerOnlyMixin, ListView):
	template_name = "gigs/my_gig_list.html"
	context_object_name = "gigs"

	def get_queryset(self):
		return Gig.objects.filter(owner=self.request.user)


class GigContactEmailView(LoginRequiredMixin, View):
	def post(self, request, pk):
		gig = get_object_or_404(Gig, pk=pk)
		form = ContactFreelancerForm(request.POST)
		if form.is_valid():
			send_mail(
				subject=f"GigCloud inquiry for: {gig.title}",
				message=(
					f"From: {form.cleaned_data['name']} <{form.cleaned_data['email']}>\n\n"
					f"Message:\n{form.cleaned_data['message']}"
				),
				from_email=None,
				recipient_list=[gig.owner.email],
				fail_silently=True,
			)
			messages.success(request, "Your email inquiry was sent to the freelancer.")
		else:
			messages.error(request, "Please submit a valid inquiry form.")
		return redirect("gigs:detail", pk=pk)
