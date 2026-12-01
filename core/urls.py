from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('opportunities/', views.opportunities, name='opportunities'),
    path('opportunities/<slug:slug>/', views.opportunity_detail, name='opportunity_detail'),
    path('opportunities/<slug:slug>/preview.png', views.opportunity_og_image, name='opportunity_og_image'),
    path('admin-code/', views.admin_code_login, name='admin_code_login'),
    path('t/', views.track_click, name='track_click'),
    path('game/', views.word_game, name='word_game'),
    path('quiz/', views.daily_quiz, name='daily_quiz'),
    path('quiz/answer/', views.quiz_answer, name='quiz_answer'),
    path('game/check/', views.word_check, name='word_check'),
]
