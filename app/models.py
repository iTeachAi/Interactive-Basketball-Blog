from django.db import models
from adminblog.models import Blog
# Create your models here.

class AiGenerated(models.Model):
    user_type = models.CharField(max_length=100)
    blog = models.ForeignKey(
        Blog,
        on_delete=models.CASCADE,
        related_name='ai_generated_answers',
        blank=True,
        null=True,
    )
    question = models.CharField(max_length=500, editable=False)
    answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
