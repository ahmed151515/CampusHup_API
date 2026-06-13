"""
courses/signals.py — Task 4
============================

Post-save receiver on Enrollment that keeps StudentProfile.gpa in sync
automatically whenever an enrollment is saved as completed with a grade.

This signal fires for BOTH v1 and v2 — GPA should always stay current.

Plan reference: plan.md § Task 4
"""

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import Enrollment


@receiver(post_save, sender=Enrollment)
def refresh_student_gpa_on_enrollment_save(sender, instance, **kwargs):
    """Recalculate student GPA whenever an enrollment is saved.

    Handles changes to status (e.g., from completed to dropped/active)
    and grade changes immediately.
    """
    if instance.student:
        instance.student.refresh_gpa()


@receiver(post_delete, sender=Enrollment)
def refresh_student_gpa_on_enrollment_delete(sender, instance, **kwargs):
    """Recalculate student GPA whenever an enrollment is deleted."""
    try:
        if instance.student:
            instance.student.refresh_gpa()
    except Exception:
        # Avoid issues if the student was cascade-deleted first
        pass
