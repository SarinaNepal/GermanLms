from django.utils import timezone
from datetime import timedelta
from .models import FlashcardProgress, Flashcard, FlashcardDeck


# Spaced repetition intervals in hours
INTERVALS = {
    'new': 0,
    'learning': 24,       # review again in 1 day
    'known': 72,          # review again in 3 days
}


def get_study_cards(student, deck, limit=20):
    """
    Returns cards due for review — in this order:
    1. New cards (never seen)
    2. Learning cards whose next_review_at is due
    3. Known cards whose next_review_at is due
    """
    now = timezone.now()
    all_cards = deck.cards.all()

    # Cards the student already has progress for
    progress_map = {
        p.card_id: p
        for p in FlashcardProgress.objects.filter(student=student, card__deck=deck)
    }

    due_cards = []

    for card in all_cards:
        progress = progress_map.get(card.id)

        if progress is None:
            # Never seen — always include
            due_cards.append(card)
        elif progress.status == FlashcardProgress.CardStatus.NEW:
            due_cards.append(card)
        elif progress.next_review_at and progress.next_review_at <= now:
            due_cards.append(card)

        if len(due_cards) >= limit:
            break

    return due_cards


def update_card_progress(student, card, known: bool) -> FlashcardProgress:
    """
    Updates progress after student marks a card known/unknown.
    """
    now = timezone.now()

    progress, _ = FlashcardProgress.objects.get_or_create(
        student=student,
        card=card
    )

    progress.times_seen += 1
    progress.last_seen_at = now

    if known:
        progress.times_correct += 1
        progress.status = FlashcardProgress.CardStatus.KNOWN
        progress.next_review_at = now + timedelta(hours=INTERVALS['known'])
    else:
        progress.status = FlashcardProgress.CardStatus.LEARNING
        progress.next_review_at = now + timedelta(hours=INTERVALS['learning'])

    progress.save()
    return progress