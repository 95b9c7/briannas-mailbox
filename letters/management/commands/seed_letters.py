"""Management command to seed sample letters and create the admin user."""

from datetime import date, timedelta

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from letters.models import LoveLetter, MailboxState


SAMPLE_LETTERS = [
    {
        "title": "You Are My Sunshine",
        "content": (
            "Brianna,\n\n"
            "Every morning I wake up grateful that you're in my life. "
            "Your smile is the first thing I think about, and your laugh "
            "is the sound I never want to stop hearing.\n\n"
            "You make ordinary days feel magical."
        ),
        "date_written": date.today() - timedelta(days=30),
        "category": "normal",
        "is_rare": False,
    },
    {
        "title": "A Thousand Little Things",
        "content": (
            "I love the way you scrunch your nose when you laugh, "
            "how you always steal the blankets, and how you hum without "
            "realizing it. These tiny things are my favorite parts of every day."
        ),
        "date_written": date.today() - timedelta(days=20),
        "category": "normal",
        "is_rare": False,
    },
    {
        "title": "My Lucky Star ✨",
        "content": (
            "This is a rare letter, Brianna — just like you are rare and "
            "irreplaceable to me. Out of everyone in the world, I found you. "
            "That has to mean something beautiful."
        ),
        "date_written": date.today() - timedelta(days=10),
        "category": "rare",
        "is_rare": True,
    },
    {
        "title": "Happy Anniversary, My Love",
        "content": (
            "Another year with you, and I'd choose you again in every lifetime. "
            "Thank you for every adventure, every quiet evening, and every moment "
            "in between. Here's to us — forever and always."
        ),
        "date_written": date.today() - timedelta(days=5),
        "category": "anniversary",
        "is_rare": False,
    },
    {
        "title": "Happy Birthday, Beautiful",
        "content": (
            "On your special day, I want you to know that the world got brighter "
            "the day you were born. I hope today is as wonderful as you are. "
            "You deserve all the happiness in the universe."
        ),
        "date_written": date.today(),
        "category": "birthday",
        "is_rare": False,
    },
    {
        "title": "🎟️ Free Date Night Voucher",
        "content": (
            "SURPRISE COUPON!\n\n"
            "Redeem this letter for one Free Date Night — your choice of "
            "restaurant, movie, or adventure. Dress code: whatever makes you "
            "feel beautiful. Date: whenever you say the word.\n\n"
            "Valid forever. No expiration. Unlimited love included."
        ),
        "date_written": date.today(),
        "category": "special_surprise",
        "is_rare": False,
    },
    {
        "title": "🤗 One Long Hug Voucher",
        "content": (
            "SURPRISE COUPON!\n\n"
            "Present this letter to Aaric for one (1) extra-long hug. "
            "Duration: until you let go. Strength: maximum. "
            "Warmth: guaranteed."
        ),
        "date_written": date.today(),
        "category": "special_surprise",
        "is_rare": False,
    },
    {
        "title": "🎬 Movie Night Voucher",
        "content": (
            "SURPRISE COUPON!\n\n"
            "Good for one cozy movie night — popcorn, blankets, and your "
            "pick of the film. Pajamas encouraged. Cuddling mandatory."
        ),
        "date_written": date.today(),
        "category": "special_surprise",
        "is_rare": False,
    },
    {
        "title": "🥞 Breakfast in Bed",
        "content": (
            "SURPRISE COUPON!\n\n"
            "Redeem for a full breakfast in bed served with love. "
            "Menu: pancakes, fresh fruit, coffee made just how you like it, "
            "and a kiss on the forehead."
        ),
        "date_written": date.today(),
        "category": "special_surprise",
        "is_rare": False,
    },
]


class Command(BaseCommand):
    help = "Seed sample love letters and create the Aaric admin account."

    def handle(self, *args, **options):
        username = settings.ADMIN_USERNAME
        password = settings.ADMIN_PASSWORD

        if not User.objects.filter(username=username).exists():
            User.objects.create_superuser(username=username, password=password)
            self.stdout.write(self.style.SUCCESS(f"Created admin user: {username}"))
        else:
            self.stdout.write(f"Admin user '{username}' already exists.")

        created = 0
        for data in SAMPLE_LETTERS:
            _, was_created = LoveLetter.objects.get_or_create(
                title=data["title"],
                defaults=data,
            )
            if was_created:
                created += 1

        # Reset unread count after bulk seed (letters auto-increment on save)
        state = MailboxState.get_singleton()
        state.unread_count = LoveLetter.objects.count()
        state.save(update_fields=["unread_count"])

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {created} new letters ({LoveLetter.objects.count()} total). "
                f"Mailbox flag is up with {state.unread_count} unread."
            )
        )
