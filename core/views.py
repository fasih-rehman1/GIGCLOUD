from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from bookings.models import Booking
from gigs.models import Gig
from portfolios.models import FreelancerProfile


class HomeView(TemplateView):
	template_name = "core/home.html"

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		context["featured_gigs"] = Gig.objects.filter(is_active=True).select_related("owner")[:8]
		context["featured_profiles"] = FreelancerProfile.objects.select_related("user")[:6]
		if self.request.user.is_authenticated:
			context["home_dashboard"] = True
			context["my_gig_count"] = self.request.user.gigs.count()
			context["my_chat_count"] = self.request.user.client_conversations.count() + self.request.user.freelancer_conversations.count()
			context["my_unread_notifications"] = self.request.user.notifications.filter(is_read=False).count()
			context["my_recent_bookings"] = Booking.objects.filter(client=self.request.user) | Booking.objects.filter(freelancer=self.request.user)
			context["my_recent_bookings"] = context["my_recent_bookings"][:4]
			if self.request.user.is_freelancer:
				context["my_recent_gigs"] = self.request.user.gigs.all()[:4]
		return context


class DashboardView(LoginRequiredMixin, TemplateView):
	template_name = "core/dashboard.html"

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		context["my_gigs"] = self.request.user.gigs.all()[:5]
		context["my_notifications"] = self.request.user.notifications.filter(is_read=False)[:5]
		context["my_active_bookings"] = Booking.objects.filter(freelancer=self.request.user, status__in=[Booking.STATUS_ACCEPTED, Booking.STATUS_IN_PROGRESS, Booking.STATUS_SUBMITTED])[:5]
		return context
