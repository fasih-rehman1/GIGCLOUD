from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView

from .models import Notification


class NotificationListView(LoginRequiredMixin, ListView):
	template_name = "notifications_app/notification_list.html"
	context_object_name = "notifications"

	def get_queryset(self):
		return Notification.objects.filter(user=self.request.user)


class NotificationMarkReadView(LoginRequiredMixin, View):
	def post(self, request, pk):
		notification = get_object_or_404(Notification, pk=pk, user=request.user)
		notification.is_read = True
		notification.save(update_fields=["is_read"])
		return redirect("notifications_app:list")
