# ============================================================
# flashcards/serializers.py
# ============================================================
 
from rest_framework import serializers
from .models import FlashcardDeck, Flashcard, UserCardProgress
 
 
class FlashcardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flashcard
        fields = [
            'id', 'front', 'back', 'example_sentence',
            'audio_url', 'image_url', 'order'
        ]
        read_only_fields = ['id']
 
 
class FlashcardDeckListSerializer(serializers.ModelSerializer):
    card_count = serializers.SerializerMethodField()
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
 
    class Meta:
        model = FlashcardDeck
        fields = [
            'id', 'title', 'description', 'cefr_level',
            'is_published', 'created_by_name', 'card_count', 'created_at'
        ]
 
    def get_card_count(self, obj):
        return obj.cards.count()
 
 
class FlashcardDeckDetailSerializer(FlashcardDeckListSerializer):
    cards = FlashcardSerializer(many=True, read_only=True)
 
    class Meta(FlashcardDeckListSerializer.Meta):
        fields = FlashcardDeckListSerializer.Meta.fields + ['cards']
 
 
class UserCardProgressSerializer(serializers.ModelSerializer):
    card = FlashcardSerializer(read_only=True)
 
    class Meta:
        model = UserCardProgress
        fields = [
            'id', 'card', 'status',
            'review_count', 'correct_count',
            'next_review', 'last_reviewed'
        ]
        read_only_fields = ['id', 'review_count', 'correct_count']
 
 
class ReviewCardSerializer(serializers.Serializer):
    """Student submits review result"""
    card_id = serializers.UUIDField()
    correct = serializers.BooleanField()
 