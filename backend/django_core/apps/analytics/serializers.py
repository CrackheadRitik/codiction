"""
Codiction — Analytics Serializers
"""

from rest_framework import serializers

from apps.analytics.models import UserTopicStats


class TopicStatsSerializer(serializers.ModelSerializer):
    """Serializer for UserTopicStats."""

    topic_name = serializers.CharField(source="topic.name", read_only=True)
    topic_slug = serializers.CharField(source="topic.slug", read_only=True)
    status = serializers.SerializerMethodField()

    class Meta:
        model = UserTopicStats
        fields = [
            "topic_name",
            "topic_slug",
            "attempted",
            "solved",
            "accuracy",
            "status",
            "last_attempted",
        ]

    def get_status(self, obj):
        if obj.accuracy < 50:
            return "weak"
        elif obj.accuracy < 70:
            return "medium"
        else:
            return "strong"