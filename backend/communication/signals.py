"""
Signals that keep ChatGroup / ChatMember in sync with course data:

  Course created        → ChatGroup created
  Enrollment created    → ChatMember created  (student user)
  CourseFaculty created → ChatMember created  (faculty user)
"""

from django.db.models.signals import post_save
from django.dispatch import receiver

from courses.models import CourseFaculty, Course, Enrollment


@receiver(post_save, sender=Course)
def create_chat_group_for_course(sender, instance: Course, created: bool, **kwargs):
    """Automatically create a ChatGroup when a new Course is saved."""
    if created:
        from communication.models import ChatGroup

        ChatGroup.objects.get_or_create(course=instance)


@receiver(post_save, sender=Enrollment)
def add_student_to_chat_group(sender, instance: Enrollment, created: bool, **kwargs):
    """Add an enrolled student to their course's chat group."""
    if created:
        from communication.models import ChatGroup, ChatMember

        try:
            if not instance.course_slot.course:
                return
            group = ChatGroup.objects.get(course=instance.course_slot.course)
        except ChatGroup.DoesNotExist:
            return

        # Enrollment.student is a StudentProfile; follow the OneToOne back to User
        user = instance.student.user
        ChatMember.objects.get_or_create(group=group, user=user)


@receiver(post_save, sender=CourseFaculty)
def add_faculty_to_chat_group(sender, instance: CourseFaculty, created: bool, **kwargs):
    """Add an assigned faculty member to their course's chat group."""
    if created:
        from communication.models import ChatGroup, ChatMember

        try:
            group = ChatGroup.objects.get(course=instance.course)
        except ChatGroup.DoesNotExist:
            return

        # CourseFaculty.faculty is a FacultyProfile; follow the OneToOne back to User
        user = instance.faculty.user
        ChatMember.objects.get_or_create(group=group, user=user)
