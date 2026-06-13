"""
courses/signals.py — Task 4
============================

Post-save receiver on Enrollment that keeps StudentProfile.gpa in sync
automatically whenever an enrollment is saved as completed with a grade.

This signal fires for BOTH v1 and v2 — GPA should always stay current.

Plan reference: plan.md § Task 4
"""

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Enrollment


@receiver(post_save, sender=Enrollment)
def refresh_student_gpa_on_enrollment_update(sender, instance, **kwargs):
    """Recalculate GPA whenever a completed, graded enrollment is saved.

    Condition: status == 'completed' AND grade is not None.
    Any other save (active, dropped, null grade) is a no-op so we never
    accidentally zero-out a GPA that should stay untouched.
    """
    if instance.status == "completed" and instance.grade is not None:
        instance.student.refresh_gpa()
