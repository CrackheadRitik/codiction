"""
Codiction — Problems Views
"""

from django.db.models import Count, Q
from rest_framework import generics, permissions
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from apps.problems.models import Problem, Topic
from apps.companies.models import Company
from apps.problems.serializers import (
    ProblemDetailSerializer,
    ProblemListSerializer,
    TopicListSerializer,
    TopicSerializer,
)


class ProblemPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class ProblemListView(generics.ListAPIView):
    """GET /api/problems/ — List problems with filters."""

    serializer_class = ProblemListSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = ProblemPagination

    def get_queryset(self):
        queryset = (
            Problem.objects.filter(is_published=True)
            .prefetch_related("topics", "companies__company")
            .order_by("-created_at")
        )

        difficulty = self.request.query_params.get("difficulty")
        if difficulty:
            queryset = queryset.filter(difficulty__iexact=difficulty)

        topic_slug = self.request.query_params.get("topic")
        if topic_slug:
            queryset = queryset.filter(topics__slug=topic_slug)

        company = self.request.query_params.get("company")
        if company:
            queryset = queryset.filter(companies__company__name__iexact=company)

        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            )

        return queryset.distinct()


class ProblemDetailView(generics.RetrieveAPIView):
    """GET /api/problems/<slug>/"""
    queryset = (
        Problem.objects.filter(is_published=True)
        .prefetch_related("topics", "test_cases", "companies__company")
    )
    serializer_class = ProblemDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"


class TopicListView(generics.ListAPIView):
    """GET /api/topics/"""
    queryset = Topic.objects.annotate(problem_count=Count("problems")).order_by("name")
    serializer_class = TopicSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


class TopicDetailView(generics.RetrieveAPIView):
    """GET /api/topics/<slug>/"""
    queryset = Topic.objects.all()
    serializer_class = TopicSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"


class CompanyListView(generics.ListAPIView):
    """GET /api/companies/ — List all companies."""
    queryset = Company.objects.all().order_by("name")
    permission_classes = [permissions.AllowAny]
    pagination_class = None

    def list(self, request, *args, **kwargs):
        companies = self.get_queryset()
        data = [{"id": str(c.id), "name": c.name} for c in companies]
        return Response(data)


# =====================================================
# FRONTEND TEMPLATE VIEWS
# =====================================================
from django.views.generic import DetailView, TemplateView


class ProblemListPageView(TemplateView):
    template_name = "problems/list.html"


class ProblemDetailPageView(DetailView):
    model = Problem
    template_name = "problems/detail.html"
    context_object_name = "problem"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Problem.objects.prefetch_related(
            "topics", "test_cases", "companies__company"
        ).filter(is_published=True)