"""
Codiction — Analytics Celery Tasks
"""

from celery import shared_task


@shared_task(bind=True, max_retries=2)
def update_topic_stats_task(self, user_id):
    """Update topic stats after submission."""
    from django.contrib.auth import get_user_model
    from apps.analytics.services import generate_weakness_report, update_user_topic_stats

    User = get_user_model()

    try:
        user = User.objects.get(id=user_id)
        update_user_topic_stats(user)
        generate_weakness_report(user)
        return f"Stats updated for {user.email}"
    except User.DoesNotExist:
        return "User not found"
    except Exception as e:
        raise self.retry(exc=e, countdown=30)