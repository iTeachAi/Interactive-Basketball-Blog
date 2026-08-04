
from django.contrib import admin
from django.urls import path, include
from .views import HomeView, SelectUserTypeView, UserAnswerView, BlogAnswersView


urlpatterns = [
    path('', HomeView.as_view(), name="home"),
    path('type/<int:blog_id>/', SelectUserTypeView.as_view(), name="user_type"),
    path('question/<int:pk>/', UserAnswerView.as_view(), name="user_question"),
    path('answers/<int:blog_id>/', BlogAnswersView.as_view(), name="blog_answers"),
]
