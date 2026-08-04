from django import forms

from .models import AiGenerated, BlogAnswer

class ParticipantTypeForm(forms.ModelForm):
    class Meta:
        model = AiGenerated
        fields = ["user_type"]

class AnswerQuestionForm(forms.ModelForm):
    answer = forms.CharField(
        widget=forms.Textarea,
        required=True,
    )

    class Meta:
        model = BlogAnswer
        fields = ["answer"]