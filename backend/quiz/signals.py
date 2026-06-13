import threading
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import transaction
from .models import SubmissionAnswer
from .tasks import run_essay_grading

@receiver(post_save, sender=SubmissionAnswer)
def auto_grade_essay(sender, instance, created, **kwargs):
    """Trigger background grading when a new Essay answer is submitted."""
    import sys
    is_testing = 'test' in sys.argv or 'pytest' in sys.modules
    
    # Only grade if this is an essay and it has text and is pending
    if (
        instance.question.question_type == 'essay' 
        and instance.text_answer 
        and instance.grading_status == SubmissionAnswer.STATUS_PENDING
    ):
        if is_testing:
            # Skip spawning thread during tests to avoid DB connection leaks
            pass
        else:
            transaction.on_commit(
                lambda: threading.Thread(
                    target=run_essay_grading,
                    args=(instance.id,),
                    daemon=True,
                ).start()
            )
