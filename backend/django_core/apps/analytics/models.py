from django.db import models

# Create your models here.
"""
Codiction — Analytics Models
"""

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.models import BaseModel


class UserTopicStats(BaseModel):
    """User's performance per topic."""

    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="topic_stats",
    )
    topic = models.ForeignKey(
        "problems.Topic",
        on_delete=models.CASCADE,
        related_name="user_stats",
    )

    attempted = models.IntegerField(default=0)
    solved = models.IntegerField(default=0)
    accuracy = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    last_attempted = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = "user_topic_stats"
        unique_together = ("user", "topic")
        ordering = ["accuracy"]
        indexes = [
            models.Index(fields=["user", "-accuracy"]),
            models.Index(fields=["topic"]),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.topic.name}: {self.accuracy}%"


class WeaknessReport(BaseModel):
    """Generated weakness report for a user."""

    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="weakness_reports",
    )
    weak_topics = models.JSONField(default=list)
    recommendations = models.JSONField(default=list)
    overall_accuracy = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    total_topics = models.IntegerField(default=0)
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "weakness_reports"
        ordering = ["-generated_at"]
        indexes = [
            models.Index(fields=["user", "-generated_at"]),
        ]

    def __str__(self):
        return f"{self.user.email} - Report {self.generated_at}"