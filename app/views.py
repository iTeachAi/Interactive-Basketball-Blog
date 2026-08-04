from django.shortcuts import render, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic import TemplateView
from django.views.generic.edit import CreateView, UpdateView
# Create your views here.
from .models import AiGenerated
from .forms import ParticipantTypeForm, AnswerQuestionForm
from adminblog.models import Blog

class HomeView(TemplateView):
    template_name = 'app/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["blogs"] = Blog.objects.all()
        return context

class SelectUserTypeView(CreateView):
    model = AiGenerated
    template_name = 'app/select_type.html'
    form_class = ParticipantTypeForm
    success_url = reverse_lazy('user_question')

    def dispatch(self, request, *args, **kwargs):
        self.selected_blog = get_object_or_404(
            Blog,
            id=self.kwargs["blog_id"],
        )

        return super().dispatch(request, *args, **kwargs)

    def form_valid(self,form):
        form.instance.blog = self.selected_blog
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            "user_question",
            kwargs={"pk": self.object.pk},
        )

class UserQuestionView(UpdateView):
    model = AiGenerated
    template_name = 'app/question.html'
    form_class = AnswerQuestionForm

    def get_success_url(self):
        return reverse("home")

