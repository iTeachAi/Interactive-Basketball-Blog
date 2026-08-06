import requests
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic import TemplateView, DetailView
from django.views.generic.edit import CreateView, UpdateView

from urllib.parse import urlencode
# Create your views here.
from .forms import ParticipantTypeForm, AnswerQuestionForm

from .services import generate_question, generate_personalized_blog

from .models import AiGenerated, BlogAnswer, PersonalizedBlog
from adminblog.models import Blog

# ---- Start of Views ------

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

    def dispatch(self, request, *args, **kwargs):
        self.selected_blog = get_object_or_404(
            Blog,
            id=self.kwargs["blog_id"],
        )

        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user_type = form.cleaned_data["user_type"]

        try:
            question_text = generate_question(
                user_type=user_type,
                blog_content=self.selected_blog.content,
            )
        except Exception as error:
            form.add_error(
                None,
                f"The question could not be generated: {error}",
            )
            return self.form_invalid(form)

        if not question_text:
            form.add_error(
                None,
                "The webhook did not generate a question.",
            )

            return self.form_invalid(form)

        
        if not question_text.strip():
            form.add_error(
                None,
                "The webhook returned an invalid question.",
            )
            return self.form_invalid(form)

        # Create AiGenerated Session
        self.object = form.save(commit=False)
        self.object.blog = self.selected_blog
        self.object.save()

        # Create the question/answer record
        self.answer_object = BlogAnswer.objects.create(
            session = self.object,
            blog= self.selected_blog,
            question = question_text,
        )
        return HttpResponseRedirect(self.get_success_url())

    
    def get_success_url(self):
        return reverse(
            "user_question",
            kwargs={"pk": self.answer_object.pk},
        )

class UserAnswerView(UpdateView):
    model = BlogAnswer
    template_name = 'app/question.html'
    form_class = AnswerQuestionForm



    def form_valid(self, form):
        self.object = form.save()


        try:
            result = generate_personalized_blog(self.object)

            personalized_blog, created = (
                PersonalizedBlog.objects.update_or_create(
                    answer=self.object,
                    defaults={
                        "title": result.get(
                            "title",
                            f"Personalized: {self.object.blog.name}",
                        ),
                        "summary": result.get("summary", ""),
                        "content": result["content"],
                    },
                )
            )

            self.request.session["personalized_blog_id"] = (
                personalized_blog.pk
            )

            messages.success(
                self.request,
                "Your personalized blog was created"
            )
        except Exception as error:
            self.request.session.pop(
                "personalized_blog_id",
                None,
            )

            messages.error(
                self.request,
                f"Your answer was saved, but the blog was not created"
                f"{error}",
            )

        return HttpResponseRedirect(self.get_success_url())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["question"] = self.object.question
        return context

    def get_success_url(self):
        return reverse(
            "blog_answers", 
            kwargs={"blog_id": self.object.blog_id})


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
        personalized_blog_id = self.request.session.get(
            "personalized_blog_id"
        )

        context["personalized_blog"]= None

        if personalized_blog_id:
            context["personalized_blog"] = (
                PersonalizedBlog.objects
                .filter(
                    pk=personalized_blog_id,
                    answer__blog=self.object,
                )
                .first()
            )
        return context


class PersonalizedBlogDetailView(DetailView):
    model = PersonalizedBlog
    template_name = "app/personalized_blog.html"
    context_object_name = "personalized_blog"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["question"] = self.object.answer.question
        return context

    