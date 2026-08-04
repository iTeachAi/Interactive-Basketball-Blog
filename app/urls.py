
from django.contrib import admin
from django.urls import path, include
from .views import HomeView, SelectUserTypeView, UserQuestionView


urlpatterns = [
    path('', HomeView.as_view(), name="home"),
    path('type/<int:blog_id>/', SelectUserTypeView.as_view(), name="user_type"),
    path('question/<int:pk>/', UserQuestionView.as_view(), name="user_question"),
]
