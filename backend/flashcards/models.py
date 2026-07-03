
import uuid
from django.db import models
from account.models import User
 
 
class FlashcardDeck(models.Model):
    """A collection of flashcards — organized by level and topic"""
 
    class CEFRLevel(models.TextChoices):
        A1 = 'A1', 'A1'
        A2 = 'A2', 'A2'
        B1 = 'B1', 'B1'
        B2 = 'B2', 'B2'
        C1 = 'C1', 'C1'
        C2 = 'C2', 'C2'
 
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_decks')
 
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    cefr_level = models.CharField(max_length=2, choices=CEFRLevel.choices)
    is_published = models.BooleanField(default=False)
 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
 
    class Meta:
        db_table = 'flashcard_decks'
        ordering = ['cefr_level', 'title']
 
    def __str__(self):
        return f"{self.title} ({self.cefr_level})"
 
 
class Flashcard(models.Model):
    """Single flashcard — German word/phrase with translation"""
 
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    deck = models.ForeignKey(FlashcardDeck, on_delete=models.CASCADE, related_name='cards')
 
    # German word/phrase
    front = models.CharField(max_length=500)
 
    # Translation / answer
    back = models.CharField(max_length=500)
 
    # Example sentence in German
    example_sentence = models.TextField(blank=True)
 
    # Audio pronunciation URL (Cloudinary)
    audio_url = models.URLField(blank=True)
 
    # Image URL
    image_url = models.URLField(blank=True)
 
    order = models.PositiveIntegerField(default=1)
 
    created_at = models.DateTimeField(auto_now_add=True)
 
    class Meta:
        db_table = 'flashcards'
        ordering = ['order']
 
    def __str__(self):
        return f"{self.front} → {self.back}"
 
 
class UserCardProgress(models.Model):
    """Tracks student's progress on each flashcard — spaced repetition"""
 
    class Status(models.TextChoices):
        NEW = 'new', 'New'
        LEARNING = 'learning', 'Learning'
        REVIEW = 'review', 'Review'
        MASTERED = 'mastered', 'Mastered'
 
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='card_progress')
    card = models.ForeignKey(Flashcard, on_delete=models.CASCADE, related_name='progress')
 
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.NEW)
 
    # How many times reviewed
    review_count = models.PositiveIntegerField(default=0)
 
    # How many times correct
    correct_count = models.PositiveIntegerField(default=0)
 
    # Next review date (spaced repetition)
    next_review = models.DateTimeField(null=True, blank=True)
 
    last_reviewed = models.DateTimeField(null=True, blank=True)
 
    class Meta:
        db_table = 'user_card_progress'
        unique_together = ['user', 'card']
 
    def __str__(self):
        return f"{self.user.full_name} — {self.card.front} ({self.status})"
 
 
