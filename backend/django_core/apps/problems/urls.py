"""
Codiction — Problems URLs
"""

from django.urls import path

from apps.problems.views import (
    CompanyListView,
    ProblemDetailView,
    ProblemListView,
    ProblemListPageView,
    TopicDetailView,
    TopicListView,
)

app_name = "problems"

urlpatterns = [
    # Frontend pages
    path("problems-page/", ProblemListPageView.as_view(), name="problem-list-page"),

    # API endpoints
    path("problems/", ProblemListView.as_view(), name="problem-list"),
    path("problems/<slug:slug>/", ProblemDetailView.as_view(), name="problem-detail"),
    path("topics/", TopicListView.as_view(), name="topic-list"),
    path("topics/<slug:slug>/", TopicDetailView.as_view(), name="topic-detail"),
    path("companies/", CompanyListView.as_view(), name="company-list"),
]