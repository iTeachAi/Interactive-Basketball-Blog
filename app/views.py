import requests
from django.http import HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic import TemplateView, DetailView
from django.views.generic.edit import CreateView, UpdateView
# Create your views here.
from .models import AiGenerated, BlogAnswer
from .forms import ParticipantTypeForm, AnswerQuestionForm
from .services import generate_question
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

    def form_valid(self, form):
        form.instance.blog = self.selected_blog
        self.object = form.save()
        try:
            question = generate_question(
                user_type=self.object.user_type,
                blog_content=self.selected_blog.content,
            )
        except (self.requests.RequestException, ValueError) as error:
            form.add_error(None, f"Unable to generate the next question right now: {error}")
            return self.form_invalid(form)
        
        answer_object = BlogAnswer.objects.create(
            session=self.object,
            blog=self.selected_blog,
            question=question,
        )

        return HttpResponseRedirect(
            reverse("user_question", kwargs={"pk": answer_object.pk})
        )

    def get_success_url(self):
        return reverse(
            "user_question",
            kwargs={"pk": self.answer_object.pk},
        )

class UserAnswerView(UpdateView):
    model = BlogAnswer
    template_name = 'app/question.html'
    form_class = AnswerQuestionForm

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["question"] = self.object.question
        return context

    def get_success_url(self):
        return reverse("blog_answers", kwargs={"blog_id": self.object.blog_id})


class BlogAnswersView(DetailView):
    model = Blog
    template_name = "app/answer.html"
    context_object_name = "blog"
    pk_url_kwarg = "blog_id"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["random_pairs"] = (
            self.object.question_answers
            .exclude(answer="")
            .order_by("?")[:3]
        )
        return context