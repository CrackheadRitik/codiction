"""
Codiction — Analytics Admin
"""

from django.contrib import admin

from apps.analytics.models import UserTopicStats, WeaknessReport


@admin.register(UserTopicStats)
class UserTopicStatsAdmin(admin.ModelAdmin):
    list_display = ["user", "topic", "solved", "attempted", "accuracy"]
    list_filter = ["topic"]
    search_fields = ["user__email", "topic__name"]


@admin.register(WeaknessReport)
class WeaknessReportAdmin(admin.ModelAdmin):
    list_display = ["user", "overall_accuracy", "total_topics", "generated_at"]
    search_fields = ["user__email"]