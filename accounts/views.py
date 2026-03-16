from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView

from .forms import LoginForm, RegisterForm


class UserRegisterView(CreateView):
	template_name = "accounts/register.html"
	form_class = RegisterForm
	success_url = reverse_lazy("core:dashboard")

	def form_valid(self, form):
		response = super().form_valid(form)
		login(self.request, self.object)
		messages.success(self.request, "Welcome to GigCloud. Account created successfully.")
		return response


class UserLoginView(LoginView):
	template_name = "accounts/login.html"
	authentication_form = LoginForm

	def get_success_url(self):
		if self.request.user.is_superuser or self.request.user.is_staff:
			return reverse("admin:index")
		return reverse("core:dashboard")


class UserLogoutView(LogoutView):
	next_page = reverse_lazy("core:home")
