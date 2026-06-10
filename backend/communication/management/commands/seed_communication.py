from django.core.management.base import BaseCommand
from communication.models import ChatGroup, ChatMember, ChatMessage
from courses.models import Course
from accounts.models import User


MESSAGES = [
    ("dr001", "Welcome everyone to the course chat! Feel free to ask questions here."),
    ("2022030001", "Thank you, Dr. Test! Looking forward to this semester."),
    ("dr001", "Our first assignment is now posted. Due in one week."),
    ("2022030001", "Understood. I will start working on it right away."),
    ("dr001", "Remember: office hours are every Wednesday 2-4 PM in Room 205."),
    ("2022030001", "Got it. I have a question about the first quiz — when will it be available?"),
    ("dr001", "The quiz will go live after next Monday's lecture. I will post a reminder here."),
    ("2022030001", "Perfect, thanks for the heads up!"),
    ("dr001", "Also, please review chapter 3 before Thursday's class."),
    ("2022030001", "Will do. Can we form study groups through this chat?"),
]


class Command(BaseCommand):
    help = "Seed chat groups, members, and messages for all active courses"

    def handle(self, *args, **options):
        courses = Course.objects.filter(is_active=True)
        if not courses.exists():
            self.stdout.write(self.style.WARNING("No active courses found."))
            return

        faculty_user = User.objects.filter(college_id="dr001").first()
        student_user = User.objects.filter(college_id="2022030001").first()

        for course in courses:
            # Ensure ChatGroup exists (normally created via signal, but seed creates manually)
            chat_group, _ = ChatGroup.objects.get_or_create(course=course)

            # Add faculty member
            if faculty_user:
                ChatMember.objects.get_or_create(group=chat_group, user=faculty_user)

            # Add student member
            if student_user:
                ChatMember.objects.get_or_create(group=chat_group, user=student_user)

            # Seed messages only if none exist yet
            if not chat_group.messages.exists():
                user_map = {"dr001": faculty_user, "2022030001": student_user}
                for college_id, content in MESSAGES:
                    sender = user_map.get(college_id)
                    if sender:
                        ChatMessage.objects.create(
                            group=chat_group,
                            sender=sender,
                            content=content,
                        )
                self.stdout.write(self.style.SUCCESS(
                    f"  Chat seeded for course: {course.course_code} ({len(MESSAGES)} messages)"
                ))
            else:
                self.stdout.write(self.style.WARNING(
                    f"  Chat already has messages for: {course.course_code}"
                ))
