"""Django admin registration for love letters."""

from django.contrib import admin

from .models import DiscoveredLetter, LoveLetter, MailboxState


@admin.register(LoveLetter)
class LoveLetterAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_rare", "date_written", "created_at")
    list_filter = ("category", "is_rare")
    search_fields = ("title", "content")


@admin.register(DiscoveredLetter)
class DiscoveredLetterAdmin(admin.ModelAdmin):
    list_display = ("letter", "is_favorite", "discovered_at")
    list_filter = ("is_favorite",)


@admin.register(MailboxState)
class MailboxStateAdmin(admin.ModelAdmin):
    list_display = ("unread_count", "last_letter_id", "updated_at")
