
from django.utils import timezone
from datetime import timedelta
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
 
from account.models import User
from .models import FlashcardDeck, Flashcard, UserCardProgress
from .serializers import (
     FlashcardDeckListSerializer, FlashcardDeckDetailSerializer,
     FlashcardSerializer, UserCardProgressSerializer, ReviewCardSerializer
 )
 
 
def is_teacher_or_admin(user):
    return user.role in ['teacher', 'admin']
 
 
# ── Public deck listing ───────────────────────────────────────────────────────
 
@api_view(['GET'])
@permission_classes([AllowAny])
def deck_list(request):
    """Public — list all published decks"""
    decks = FlashcardDeck.objects.filter(is_published=True).select_related('created_by')
 
    cefr = request.query_params.get('cefr_level')
    if cefr:
        decks = decks.filter(cefr_level=cefr)
 
    return Response(FlashcardDeckListSerializer(decks, many=True).data)
 
 
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def deck_detail(request, pk):
    """Get full deck with all cards"""
    try:
        deck = FlashcardDeck.objects.prefetch_related('cards').get(
            pk=pk, is_published=True
        )
    except FlashcardDeck.DoesNotExist:
        return Response({'error': 'Deck not found.'}, status=status.HTTP_404_NOT_FOUND)
 
    return Response(FlashcardDeckDetailSerializer(deck).data)
 
 
# ── Student — study cards ─────────────────────────────────────────────────────
 
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def study_deck(request, pk):
    """
    Get cards for studying with progress info.
    Returns cards due for review first, then new cards.
    """
    try:
        deck = FlashcardDeck.objects.prefetch_related('cards').get(
            pk=pk, is_published=True
        )
    except FlashcardDeck.DoesNotExist:
        return Response({'error': 'Deck not found.'}, status=status.HTTP_404_NOT_FOUND)
 
    cards = deck.cards.all()
    now = timezone.now()
 
    result = []
    for card in cards:
        progress, _ = UserCardProgress.objects.get_or_create(
            user=request.user,
            card=card,
            defaults={'status': 'new'}
        )
 
        # Include card if: new, or due for review
        is_due = (
            progress.status == 'new' or
            progress.next_review is None or
            progress.next_review <= now
        )
 
        result.append({
            'card': FlashcardSerializer(card).data,
            'status': progress.status,
            'is_due': is_due,
            'review_count': progress.review_count,
            'correct_count': progress.correct_count,
        })
 
    # Sort: due cards first, then by status
    result.sort(key=lambda x: (not x['is_due'], x['status']))
 
    return Response({
        'deck': FlashcardDeckListSerializer(deck).data,
        'cards': result,
        'due_count': sum(1 for r in result if r['is_due']),
        'total': len(result)
    })
 
 
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def review_card(request):
    """
    Student reviews a card and marks correct/incorrect.
    Updates progress using simple spaced repetition:
    - Correct: next review in 1, 3, 7, 14, 30 days
    - Incorrect: next review in 1 day, reset to learning
    """
    serializer = ReviewCardSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
 
    card_id = serializer.validated_data['card_id']
    correct = serializer.validated_data['correct']
 
    try:
        card = Flashcard.objects.get(pk=card_id)
    except Flashcard.DoesNotExist:
        return Response({'error': 'Card not found.'}, status=status.HTTP_404_NOT_FOUND)
 
    progress, _ = UserCardProgress.objects.get_or_create(
        user=request.user,
        card=card,
        defaults={'status': 'new'}
    )
 
    now = timezone.now()
    progress.review_count += 1
    progress.last_reviewed = now
 
    if correct:
        progress.correct_count += 1
        # Spaced repetition intervals
        intervals = [1, 3, 7, 14, 30]
        interval_index = min(progress.correct_count - 1, len(intervals) - 1)
        days = intervals[interval_index]
        progress.next_review = now + timedelta(days=days)
 
        # Update status
        if progress.correct_count >= 5:
            progress.status = 'mastered'
        elif progress.correct_count >= 2:
            progress.status = 'review'
        else:
            progress.status = 'learning'
    else:
        # Incorrect — reset and review tomorrow
        progress.next_review = now + timedelta(days=1)
        progress.status = 'learning'
 
    progress.save()
 
    return Response({
        'card_id': str(card_id),
        'correct': correct,
        'status': progress.status,
        'next_review': progress.next_review,
        'review_count': progress.review_count,
        'correct_count': progress.correct_count,
    })
 
 
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_progress(request):
    """Student's flashcard progress overview"""
    progress = UserCardProgress.objects.filter(
        user=request.user
    ).select_related('card__deck')
 
    now = timezone.now()
 
    return Response({
        'total_cards': progress.count(),
        'mastered': progress.filter(status='mastered').count(),
        'learning': progress.filter(status='learning').count(),
        'review': progress.filter(status='review').count(),
        'new': progress.filter(status='new').count(),
        'due_today': progress.filter(next_review__lte=now).count(),
    })
 
 
# ── Admin/Teacher — manage decks ──────────────────────────────────────────────
 
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def manage_decks(request):
    """Admin/Teacher creates and manages decks"""
    if not is_teacher_or_admin(request.user):
        return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
 
    if request.method == 'GET':
        decks = FlashcardDeck.objects.filter(
            created_by=request.user
        ).prefetch_related('cards')
        return Response(FlashcardDeckListSerializer(decks, many=True).data)
 
    serializer = FlashcardDeckListSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    deck = serializer.save(created_by=request.user)
    return Response(FlashcardDeckDetailSerializer(deck).data, status=status.HTTP_201_CREATED)
 
 
@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def manage_deck_detail(request, pk):
    if not is_teacher_or_admin(request.user):
        return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
 
    try:
        deck = FlashcardDeck.objects.get(pk=pk, created_by=request.user)
    except FlashcardDeck.DoesNotExist:
        return Response({'error': 'Deck not found.'}, status=status.HTTP_404_NOT_FOUND)
 
    if request.method == 'GET':
        return Response(FlashcardDeckDetailSerializer(deck).data)
 
    if request.method == 'PATCH':
        serializer = FlashcardDeckListSerializer(deck, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(FlashcardDeckDetailSerializer(deck).data)
 
    deck.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
 
 
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_card(request, deck_pk):
    """Add card to deck"""
    if not is_teacher_or_admin(request.user):
        return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
 
    try:
        deck = FlashcardDeck.objects.get(pk=deck_pk, created_by=request.user)
    except FlashcardDeck.DoesNotExist:
        return Response({'error': 'Deck not found.'}, status=status.HTTP_404_NOT_FOUND)
 
    serializer = FlashcardSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    card = serializer.save(deck=deck)
    return Response(FlashcardSerializer(card).data, status=status.HTTP_201_CREATED)
 
 
@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def manage_card(request, pk):
    """Edit or delete a card"""
    if not is_teacher_or_admin(request.user):
        return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
 
    try:
        card = Flashcard.objects.select_related('deck').get(
            pk=pk, deck__created_by=request.user
        )
    except Flashcard.DoesNotExist:
        return Response({'error': 'Card not found.'}, status=status.HTTP_404_NOT_FOUND)
 
    if request.method == 'PATCH':
        serializer = FlashcardSerializer(card, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(FlashcardSerializer(card).data)
 
    card.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
 