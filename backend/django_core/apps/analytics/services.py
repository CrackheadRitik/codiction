"""
Codiction — Analytics Services
"""

from collections import Counter

from django.db.models import Avg
from django.utils import timezone

from apps.analytics.models import UserTopicStats, WeaknessReport
from apps.problems.models import Problem, ProblemTopic
from apps.submissions.models import Submission


def update_user_topic_stats(user):
    """Recalculate topic stats for a user based on submissions."""
    solved_problems = (
        Submission.objects
        .filter(user=user, verdict=Submission.Verdict.AC, is_sample_run=False)
        .values_list("problem_id", flat=True)
        .distinct()
    )

    attempted_problems = (
        Submission.objects
        .filter(user=user, is_sample_run=False)
        .values_list("problem_id", flat=True)
        .distinct()
    )

    solved_topics = ProblemTopic.objects.filter(
        problem_id__in=solved_problems
    ).values_list("topic_id", flat=True)

    attempted_topics = ProblemTopic.objects.filter(
        problem_id__in=attempted_problems
    ).values_list("topic_id", flat=True)

    solved_counts = Counter(solved_topics)
    attempted_counts = Counter(attempted_topics)

    all_topics = set(solved_counts.keys()) | set(attempted_counts.keys())

    for topic_id in all_topics:
        solved = solved_counts.get(topic_id, 0)
        attempted = attempted_counts.get(topic_id, 0)
        accuracy = (solved / attempted * 100) if attempted > 0 else 0

        UserTopicStats.objects.update_or_create(
            user=user,
            topic_id=topic_id,
            defaults={
                "solved": solved,
                "attempted": attempted,
                "accuracy": accuracy,
                "last_attempted": timezone.now(),
            },
        )


def generate_weakness_report(user):
    """Generate weakness report for a user."""
    stats = UserTopicStats.objects.filter(user=user).select_related("topic")

    if not stats.exists():
        return WeaknessReport.objects.create(
            user=user,
            weak_topics=[],
            recommendations=[],
            overall_accuracy=0,
            total_topics=0,
        )

    weak_topics = []
    for stat in stats:
        topic_data = {
            "topic": stat.topic.name,
            "topic_slug": stat.topic.slug,
            "solved": stat.solved,
            "attempted": stat.attempted,
            "accuracy": float(stat.accuracy),
        }
        if stat.accuracy < 50:
            weak_topics.append(topic_data)

    weak_topics.sort(key=lambda x: x["accuracy"])

    recommendations = []
    for weak_topic_data in weak_topics[:3]:
        topic_slug = weak_topic_data["topic_slug"]
        unsolved = (
            Problem.objects
            .filter(topics__slug=topic_slug, is_published=True)
            .exclude(
                id__in=Submission.objects.filter(
                    user=user, verdict=Submission.Verdict.AC
                ).values_list("problem_id", flat=True)
            )
            .order_by("difficulty")[:2]
        )

        for problem in unsolved:
            recommendations.append({
                "problem_id": str(problem.id),
                "title": problem.title,
                "slug": problem.slug,
                "difficulty": problem.difficulty,
                "topic": weak_topic_data["topic"],
                "reason": f"You're weak in {weak_topic_data['topic']} ({weak_topic_data['accuracy']:.0f}%)",
            })

    overall = stats.aggregate(avg=Avg("accuracy"))["avg"] or 0

    return WeaknessReport.objects.create(
        user=user,
        weak_topics=weak_topics[:5],
        recommendations=recommendations[:5],
        overall_accuracy=overall,
        total_topics=stats.count(),
    )


def get_latest_weakness_report(user):
    """Get most recent weakness report."""
    return WeaknessReport.objects.filter(user=user).order_by("-generated_at").first()