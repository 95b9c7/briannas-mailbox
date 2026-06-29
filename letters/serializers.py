"""REST serializers for love letters and mailbox state."""

from rest_framework import serializers

from .models import DiscoveredLetter, LoveLetter, MailboxState


class LoveLetterSerializer(serializers.ModelSerializer):
    """Public letter payload shown when Brianna opens the mailbox."""

    is_favorite = serializers.SerializerMethodField()

    class Meta:
        model = LoveLetter
        fields = [
            "id",
            "title",
            "content",
            "date_written",
            "category",
            "is_rare",
            "is_favorite",
            "created_at",
        ]

    def get_is_favorite(self, obj):
        discovery = DiscoveredLetter.objects.filter(letter=obj).first()
        return discovery.is_favorite if discovery else False


class LoveLetterAdminSerializer(serializers.ModelSerializer):
    """Full letter fields for Aaric's admin panel."""

    class Meta:
        model = LoveLetter
        fields = [
            "id",
            "title",
            "content",
            "date_written",
            "category",
            "is_rare",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]

    def validate(self, data):
        category = data.get("category", getattr(self.instance, "category", "normal"))
        if category == LoveLetter.Category.RARE:
            data["is_rare"] = True
        return data


class DiscoveredLetterSerializer(serializers.ModelSerializer):
    """Memory Book entry with nested letter details."""

    letter = LoveLetterSerializer(read_only=True)

    class Meta:
        model = DiscoveredLetter
        fields = ["id", "letter", "is_favorite", "discovered_at"]


class MailboxStatusSerializer(serializers.Serializer):
    """Mailbox flag and unread banner data."""

    unread_count = serializers.IntegerField()
    flag_up = serializers.BooleanField()
    has_new_mail = serializers.BooleanField()
    total_letters = serializers.IntegerField()


class DashboardSerializer(serializers.Serializer):
    """Admin dashboard statistics."""

    total_letters = serializers.IntegerField()
    unread_count = serializers.IntegerField()
    last_letter_added = serializers.DateTimeField(allow_null=True)
    last_letter_title = serializers.CharField(allow_null=True)
