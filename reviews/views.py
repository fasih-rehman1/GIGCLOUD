from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView

from bookings.models import Booking

from .forms import ReviewForm
from .models import Review


class ReviewCreateView(LoginRequiredMixin, CreateView):
	template_name = "reviews/review_form.html"
	form_class = ReviewForm
	success_url = reverse_lazy("bookings:list")

	def dispatch(self, request, *args, **kwargs):
		self.booking = get_object_or_404(Booking, pk=kwargs["booking_id"], client=request.user)
		return super().dispatch(request, *args, **kwargs)

	def form_valid(self, form):
		form.instance.booking = self.booking
		form.instance.gig = self.booking.gig
		form.instance.reviewer = self.request.user
		form.instance.reviewed_user = self.booking.freelancer
		return super().form_valid(form)
