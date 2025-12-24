from django.db.models.signals import m2m_changed
from django.dispatch import receiver

from .models import Exam


@receiver(m2m_changed, sender=Exam.subtests.through)
def update_exam_total_duration(sender, instance: Exam, action: str, **kwargs):
    """Recalculate total duration when subtests are changed."""
    if action in {"post_add", "post_remove", "post_clear"}:
        instance.recalculate_total_duration()


