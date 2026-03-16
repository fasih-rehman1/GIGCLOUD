from django.contrib import admin

from .models import Conversation, Message


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
	list_display = ("gig", "client", "freelancer", "updated_at")
	search_fields = ("gig__title", "client__username", "freelancer__username")
	list_filter = ("updated_at",)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
	list_display = ("conversation", "sender", "offer_rate", "is_read", "created_at")
	search_fields = ("content", "sender__username", "conversation__gig__title")
	list_filter = ("is_read", "created_at")

# Register your models here.
