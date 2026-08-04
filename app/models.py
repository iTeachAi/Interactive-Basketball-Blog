from django.db import models
from adminblog.models import Blog
# Create your models here.

class AiGenerated(models.Model):
    USER_CHOICES = {
        'parent':'parent',
        'coach':'coach',
        'player':'player',
        'owner/organization':'owner/organization',
        'athletic director':'athletic director',
        'trainer':'trainer',
        'fan':'fan',
    }
    user_type = models.CharField(max_length=100, choices=USER_CHOICES)
    blog = models.ForeignKey(
        Blog,
        on_delete=models.CASCADE,
        related_name='ai_generated_answers',
        blank=True,
        null=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

class BlogAnswer(models.Model):
    session = models.ForeignKey(
        "AiGenerated",
        on_delete=models.CASCADE,
        related_name='answers',
    )
    blog = models.ForeignKey(
        Blog,
        on_delete=models.CASCADE,
        related_name='question_answers'
    )
    question = models.CharField(max_length=500, editable=False)
    answer = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
