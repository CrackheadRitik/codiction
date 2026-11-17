"""
Codiction — Analytics Views
"""

from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.analytics.models import UserTopicStats
from apps.analytics.serializers import TopicStatsSerializer
from apps.analytics.services import (
    generate_weakness_report,
    get_latest_weakness_report,
    update_user_topic_stats,
)


class WeaknessAnalysisView(APIView):
    """
    GET /api/analytics/weakness/
    Returns the latest weakness report for the current user.
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        report = get_latest_weakness_report(user)

        if not report:
            update_user_topic_stats(user)
            report = generate_weakness_report(user)

        stats = UserTopicStats.objects.filter(user=user).select_related("topic")
        topic_stats = TopicStatsSerializer(stats, many=True).data

        return Response({
            "overall_accuracy": float(report.overall_accuracy),
            "total_topics": report.total_topics,
            "weak_topics": report.weak_topics,
            "recommendations": report.recommendations,
            "topic_stats": topic_stats,
            "generated_at": report.generated_at,
        })


class RegenerateWeaknessView(APIView):
    """
    POST /api/analytics/weakness/regenerate/
    Force regenerate the weakness report.
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        update_user_topic_stats(user)
        report = generate_weakness_report(user)

        return Response({
            "message": "Weakness report regenerated",
            "generated_at": report.generated_at,
        })