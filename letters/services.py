"""
Business logic for weighted random letter selection.

Category weights (approximate appearance rates):
  - Normal:           ~70%
  - Rare:             ~5%
  - Anniversary:      ~8%
  - Birthday:         ~8%
  - Special Surprise: ~9%
"""

import random

from django.utils import timezone

from .models import DiscoveredLetter, LoveLetter, MailboxState

# Relative weights when picking a random letter
CATEGORY_WEIGHTS = {
    LoveLetter.Category.NORMAL: 70,
    LoveLetter.Category.RARE: 5,
    LoveLetter.Category.ANNIVERSARY: 8,
    LoveLetter.Category.BIRTHDAY: 8,
    LoveLetter.Category.SPECIAL_SURPRISE: 9,
}


def get_weighted_random_letter(exclude_id=None):
    """
    Pick a random letter using category weights.
    Never returns the same letter twice in a row (exclude_id).
    """
    letters = list(LoveLetter.objects.all())
    if not letters:
        return None

    if exclude_id is not None:
        filtered = [letter for letter in letters if letter.id != exclude_id]
        if filtered:
            letters = filtered

    if len(letters) == 1:
        return letters[0]

    weighted_pool = []
    for letter in letters:
        weight = CATEGORY_WEIGHTS.get(letter.category, 10)
        if letter.is_rare and letter.category != LoveLetter.Category.RARE:
            weight = max(1, weight // 4)
        weighted_pool.extend([letter] * weight)

    return random.choice(weighted_pool)


def open_random_letter():
    """
    Select a letter, record discovery, update mailbox state, and return it.
    """
    state = MailboxState.get_singleton()
    letter = get_weighted_random_letter(exclude_id=state.last_letter_id)
    if letter is None:
        return None

    state.last_letter_id = letter.id
    if state.unread_count > 0:
        state.unread_count -= 1
    state.save(update_fields=["last_letter_id", "unread_count", "updated_at"])

    DiscoveredLetter.objects.get_or_create(letter=letter)

    return letter


def get_mailbox_status():
    """Return current flag and unread info for the homepage."""
    state = MailboxState.get_singleton()
    total = LoveLetter.objects.count()
    return {
        "unread_count": state.unread_count,
        "flag_up": state.unread_count > 0,
        "has_new_mail": state.unread_count > 0,
        "total_letters": total,
    }


def get_dashboard_stats():
    """Aggregate stats for Aaric's admin dashboard."""
    state = MailboxState.get_singleton()
    last = LoveLetter.objects.order_by("-created_at").first()
    return {
        "total_letters": LoveLetter.objects.count(),
        "unread_count": state.unread_count,
        "last_letter_added": last.created_at if last else None,
        "last_letter_title": last.title if last else None,
    }


def toggle_favorite(letter_id):
    """Toggle favorite heart for a discovered letter."""
    discovery, created = DiscoveredLetter.objects.get_or_create(
        letter_id=letter_id,
        defaults={"discovered_at": timezone.now()},
    )
    discovery.is_favorite = not discovery.is_favorite
    discovery.save(update_fields=["is_favorite"])
    return discovery.is_favorite
