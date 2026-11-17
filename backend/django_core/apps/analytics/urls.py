"""
Codiction — Analytics URLs
"""

from django.urls import path

from apps.analytics.views import (
    RegenerateWeaknessView,
    WeaknessAnalysisView,
)

app_name = "analytics"

urlpatterns = [
    path("weakness/", WeaknessAnalysisView.as_view(), name="weakness"),
    path("weakness/regenerate/", RegenerateWeaknessView.as_view(), name="weakness-regenerate"),
]