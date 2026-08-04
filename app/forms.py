from django import forms

from .models import AiGenerated

class ParticipantTypeForm(forms.ModelForm):
    class Meta:
        model = AiGenerated
        fields = ["user_type"]

class AnswerQuestionForm(forms.ModelForm):
    class Meta:
        model = AiGenerated
        fields = ["answer"]