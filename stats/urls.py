from django.urls import path
from . import views

urlpatterns = [
    path('standings/', views.standings, name='standings'),
    path('leaderboards/', views.leaderboards, name='leaderboards'),
    path('scores/', views.scores, name='scores'),
]
