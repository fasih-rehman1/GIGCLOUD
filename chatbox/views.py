from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import DetailView, ListView

from gigs.models import Gig
from notifications_app.models import Notification
from notifications_app.utils import create_notification

from .forms import MessageForm
from .models import Conversation, Message


class ConversationListView(LoginRequiredMixin, ListView):
	template_name = "chatbox/conversation_list.html"
	context_object_name = "conversations"

	def get_queryset(self):
		return Conversation.objects.filter(
			client=self.request.user,
		) | Conversation.objects.filter(
			freelancer=self.request.user,
		)


class StartConversationView(LoginRequiredMixin, View):
	def post(self, request, gig_id):
		gig = get_object_or_404(Gig, pk=gig_id, is_active=True)
		if request.user == gig.owner:
			return redirect("gigs:detail", pk=gig.id)
		conversation, _ = Conversation.objects.get_or_create(
			gig=gig,
			client=request.user,
			freelancer=gig.owner,
		)
		return redirect("chatbox:room", pk=conversation.pk)


class ConversationRoomView(LoginRequiredMixin, DetailView):
	template_name = "chatbox/conversation_room.html"
	model = Conversation
	context_object_name = "conversation"

	def dispatch(self, request, *args, **kwargs):
		conversation = self.get_object()
		if request.user not in (conversation.client, conversation.freelancer):
			return redirect("chatbox:list")
		return super().dispatch(request, *args, **kwargs)

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		context["message_form"] = MessageForm()
		context["messages"] = self.object.messages.select_related("sender")
		context["booking"] = getattr(self.object, "booking", None)
		return context


class MessageListAjaxView(LoginRequiredMixin, View):
	def get(self, request, pk):
		conversation = get_object_or_404(Conversation, pk=pk)
		if request.user not in (conversation.client, conversation.freelancer):
			return JsonResponse({"error": "Unauthorized"}, status=403)

		Message.objects.filter(conversation=conversation).exclude(sender=request.user).update(is_read=True)
		payload = [
			{
				"sender": message.sender.username,
				"content": message.content,
				"offer_rate": str(message.offer_rate) if message.offer_rate is not None else None,
				"created_at": message.created_at.strftime("%Y-%m-%d %H:%M"),
			}
			for message in conversation.messages.select_related("sender")
		]
		return JsonResponse({"messages": payload})


class SendMessageAjaxView(LoginRequiredMixin, View):
	def post(self, request, pk):
		conversation = get_object_or_404(Conversation, pk=pk)
		if request.user not in (conversation.client, conversation.freelancer):
			return JsonResponse({"error": "Unauthorized"}, status=403)

		form = MessageForm(request.POST)
		if not form.is_valid():
			return JsonResponse({"error": form.errors}, status=400)

		message = Message.objects.create(
			conversation=conversation,
			sender=request.user,
			content=form.cleaned_data["content"],
			offer_rate=form.cleaned_data.get("offer_rate"),
		)
		receiver = conversation.freelancer if request.user == conversation.client else conversation.client
		create_notification(
			receiver,
			"New chat message",
			f"New message in conversation for gig: {conversation.gig.title}",
			kind=Notification.TYPE_MESSAGE,
		)
		return JsonResponse(
			{
				"sender": message.sender.username,
				"content": message.content,
				"offer_rate": str(message.offer_rate) if message.offer_rate is not None else None,
				"created_at": message.created_at.strftime("%Y-%m-%d %H:%M"),
			}
		)
