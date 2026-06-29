"""
Database models for Brianna's Mailbox.

LoveLetter stores each note Aaric writes.
MailboxState is a singleton tracking the raised flag and last random pick.
DiscoveredLetter tracks letters Brianna has opened (Memory Book + favorites).
"""

from django.db import models


class LoveLetter(models.Model):
    """A single love letter, coupon, or milestone note from Aaric."""

    class Category(models.TextChoices):
        NORMAL = "normal", "Normal"
        RARE = "rare", "Rare"
        ANNIVERSARY = "anniversary", "Anniversary"
        BIRTHDAY = "birthday", "Birthday"
        SPECIAL_SURPRISE = "special_surprise", "Special Surprise"

    title = models.CharField(max_length=200)
    content = models.TextField()
    date_written = models.DateField()
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.NORMAL,
    )
    is_rare = models.BooleanField(
        default=False,
        help_text="Rare letters appear with a small random chance.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            state = MailboxState.get_singleton()
            state.unread_count += 1
            state.save(update_fields=["unread_count", "updated_at"])


class MailboxState(models.Model):
    """
    Singleton row tracking mailbox flag and anti-repeat random selection.
    """

    unread_count = models.PositiveIntegerField(default=0)
    last_letter_id = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Prevents the same letter appearing twice in a row.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Mailbox State"
        verbose_name_plural = "Mailbox State"

    @classmethod
    def get_singleton(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class DiscoveredLetter(models.Model):
    """Letters Brianna has opened — powers the Memory Book and favorites."""

    letter = models.ForeignKey(
        LoveLetter,
        on_delete=models.CASCADE,
        related_name="discoveries",
    )
    is_favorite = models.BooleanField(default=False)
    discovered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-discovered_at"]
        unique_together = [["letter"]]

    def __str__(self):
        return f"{self.letter.title} ({'♥' if self.is_favorite else '○'})"
