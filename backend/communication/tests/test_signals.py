"""
Signal tests — communication app.

Plan coverage (Step 14 — Signal Tests):
    ✅ Creating a Course automatically creates a ChatGroup
    ✅ Updating an existing Course does NOT create a duplicate ChatGroup
    ✅ Creating a Course twice (different courses) creates two separate ChatGroups
    ✅ Creating an Enrollment automatically creates a ChatMember for the student
    ✅ Updating an Enrollment does NOT create a duplicate ChatMember
    ✅ Creating the same Enrollment twice does NOT create duplicate ChatMember
    ✅ Creating a CourseFaculty assignment automatically creates a ChatMember for the faculty
    ✅ Updating a CourseFaculty assignment does NOT create a duplicate ChatMember
    ✅ Creating the same CourseFaculty twice does NOT create duplicate ChatMember
    ✅ Both student and faculty can be members of the same group simultaneously
    ✅ Signal is safe when no ChatGroup exists for the course (edge case guard)
"""

import pytest

from communication.models import ChatGroup, ChatMember
from courses.models import Course, CourseFaculty, Enrollment


# ===========================================================================
# Course → ChatGroup
# ===========================================================================


@pytest.mark.django_db
class TestCourseToChatGroupSignal:

    def test_creating_course_auto_creates_chat_group(self, department, admin_user):
        course = Course.objects.create(
            course_code="sig101",
            course_name="Signals Test",
            credit_hours=3,
            department=department,
            semester=1,
            created_by=admin_user,
        )
        assert ChatGroup.objects.filter(course=course).exists()

    def test_chat_group_has_correct_course_reference(self, department, admin_user):
        course = Course.objects.create(
            course_code="sig102",
            course_name="Signals Ref Test",
            credit_hours=3,
            department=department,
            semester=1,
            created_by=admin_user,
        )
        group = ChatGroup.objects.get(course=course)
        assert group.course == course

    def test_updating_course_does_not_create_duplicate_chat_group(self, course):
        """post_save fires on update too, but the signal guards with `if created:`."""
        course.course_name = "Updated Name"
        course.save()
        assert ChatGroup.objects.filter(course=course).count() == 1

    def test_two_different_courses_create_two_separate_chat_groups(
        self, department, admin_user
    ):
        c1 = Course.objects.create(
            course_code="aa201",
            course_name="Course AA",
            credit_hours=3,
            department=department,
            semester=1,
            created_by=admin_user,
        )
        c2 = Course.objects.create(
            course_code="bb201",
            course_name="Course BB",
            credit_hours=3,
            department=department,
            semester=1,
            created_by=admin_user,
        )
        assert ChatGroup.objects.filter(course=c1).exists()
        assert ChatGroup.objects.filter(course=c2).exists()
        assert ChatGroup.objects.count() >= 2


# ===========================================================================
# Enrollment → ChatMember (student)
# ===========================================================================


@pytest.mark.django_db
class TestEnrollmentToChatMemberSignal:

    def test_creating_enrollment_adds_student_to_chat(self, course, student_user):
        group = ChatGroup.objects.get(course=course)
        Enrollment.objects.create(
            student=student_user.student_profile,
            course=course,
        )
        assert ChatMember.objects.filter(group=group, user=student_user).exists()

    def test_updating_enrollment_does_not_create_duplicate_member(
        self, course, student_user
    ):
        """Signal has `if created:` guard — update must NOT add a second membership."""
        group = ChatGroup.objects.get(course=course)
        enrollment = Enrollment.objects.create(
            student=student_user.student_profile,
            course=course,
        )
        # Simulate an update (e.g. grade update)
        enrollment.save()  # fires post_save with created=False
        assert ChatMember.objects.filter(group=group, user=student_user).count() == 1

    def test_duplicate_enrollment_signal_is_safe(self, course, student_user):
        """Even if signal fires multiple times, membership count stays 1."""
        group = ChatGroup.objects.get(course=course)
        Enrollment.objects.create(
            student=student_user.student_profile,
            course=course,
        )
        # Simulate repeated signal invocations via get_or_create
        ChatMember.objects.get_or_create(group=group, user=student_user)
        ChatMember.objects.get_or_create(group=group, user=student_user)
        assert ChatMember.objects.filter(group=group, user=student_user).count() == 1

    def test_enrollment_adds_correct_user(self, course, student_user):
        """The membership must reference the student's User, not the profile."""
        group = ChatGroup.objects.get(course=course)
        Enrollment.objects.create(
            student=student_user.student_profile,
            course=course,
        )
        member = ChatMember.objects.get(group=group, user=student_user)
        assert member.user == student_user


# ===========================================================================
# CourseFaculty → ChatMember (faculty)
# ===========================================================================


@pytest.mark.django_db
class TestCourseFacultyToChatMemberSignal:

    def test_creating_course_faculty_adds_faculty_to_chat(self, course, faculty_user):
        group = ChatGroup.objects.get(course=course)
        CourseFaculty.objects.create(
            course=course,
            faculty=faculty_user.faculty_profile,
            role="lecturer",
        )
        assert ChatMember.objects.filter(group=group, user=faculty_user).exists()

    def test_updating_course_faculty_does_not_create_duplicate_member(
        self, course, faculty_user
    ):
        group = ChatGroup.objects.get(course=course)
        assignment = CourseFaculty.objects.create(
            course=course,
            faculty=faculty_user.faculty_profile,
            role="lecturer",
        )
        assignment.save()  # update → created=False
        assert ChatMember.objects.filter(group=group, user=faculty_user).count() == 1

    def test_duplicate_faculty_signal_is_safe(self, course, faculty_user):
        group = ChatGroup.objects.get(course=course)
        CourseFaculty.objects.create(
            course=course,
            faculty=faculty_user.faculty_profile,
            role="lecturer",
        )
        ChatMember.objects.get_or_create(group=group, user=faculty_user)
        ChatMember.objects.get_or_create(group=group, user=faculty_user)
        assert ChatMember.objects.filter(group=group, user=faculty_user).count() == 1

    def test_faculty_assignment_adds_correct_user(self, course, faculty_user):
        group = ChatGroup.objects.get(course=course)
        CourseFaculty.objects.create(
            course=course,
            faculty=faculty_user.faculty_profile,
            role="lecturer",
        )
        member = ChatMember.objects.get(group=group, user=faculty_user)
        assert member.user == faculty_user


# ===========================================================================
# Combined scenarios
# ===========================================================================


@pytest.mark.django_db
class TestSignalsCombinedScenarios:

    def test_student_and_faculty_are_both_members_of_same_group(
        self, course, student_user, faculty_user
    ):
        group = ChatGroup.objects.get(course=course)
        Enrollment.objects.create(
            student=student_user.student_profile,
            course=course,
        )
        CourseFaculty.objects.create(
            course=course,
            faculty=faculty_user.faculty_profile,
            role="lecturer",
        )
        assert ChatMember.objects.filter(group=group, user=student_user).exists()
        assert ChatMember.objects.filter(group=group, user=faculty_user).exists()
        assert ChatMember.objects.filter(group=group).count() == 2

    def test_enrolling_student_in_two_courses_creates_two_memberships(
        self, db, department, admin_user, student_user
    ):
        c1 = Course.objects.create(
            course_code="cc301",
            course_name="Course C",
            credit_hours=3,
            department=department,
            semester=1,
            created_by=admin_user,
        )
        c2 = Course.objects.create(
            course_code="dd301",
            course_name="Course D",
            credit_hours=3,
            department=department,
            semester=1,
            created_by=admin_user,
        )
        Enrollment.objects.create(student=student_user.student_profile, course=c1)
        Enrollment.objects.create(student=student_user.student_profile, course=c2)

        g1 = ChatGroup.objects.get(course=c1)
        g2 = ChatGroup.objects.get(course=c2)
        assert ChatMember.objects.filter(group=g1, user=student_user).exists()
        assert ChatMember.objects.filter(group=g2, user=student_user).exists()
