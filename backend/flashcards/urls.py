
from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.deck_list, name='deck-list'),
    path('<uuid:pk>/', views.deck_detail, name='deck-detail'),

    # Student
    path('<uuid:pk>/study/', views.study_deck, name='study-deck'),
    path('review/', views.review_card, name='review-card'),
    path('progress/', views.my_progress, name='flashcard-progress'),

    # Admin/Teacher
    path('manage/', views.manage_decks, name='manage-decks'),
    path('manage/<uuid:pk>/', views.manage_deck_detail, name='manage-deck-detail'),
    path('manage/<uuid:deck_pk>/cards/', views.add_card, name='add-card'),
    path('manage/cards/<uuid:pk>/', views.manage_card, name='manage-card'),
]