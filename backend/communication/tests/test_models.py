"""
Model tests — communication app.

Plan coverage (Step 14 — Model Tests):
    ✅ ChatGroup is created with valid Course
    ✅ ChatGroup raises IntegrityError on duplicate course
    ✅ ChatGroup __str__ includes course_code
    ✅ ChatGroup has created_at auto-set
    ✅ ChatGroup is deleted when Course is deleted (CASCADE)
    ✅ ChatMember is created with valid group and user
    ✅ ChatMember raises IntegrityError on duplicate (group, user)
    ✅ ChatMember get_or_create is idempotent
    ✅ ChatMember joined_at is auto-set
    ✅ ChatMember is deleted when ChatGroup is deleted (CASCADE)
    ✅ ChatMember is deleted when User is deleted (CASCADE)
    ✅ ChatMessage is created with valid content
    ✅ ChatMessage raises ValidationError when content is empty string
    ✅ ChatMessage raises ValidationError when content exceeds 2000 chars
    ✅ ChatMessage content of exactly 1 char is valid
    ✅ ChatMessage content of exactly 2000 chars is valid
    ✅ ChatMessage ordering is newest first (model Meta.ordering)
    ✅ ChatMessage created_at is auto-set
    ✅ ChatMessage __str__ returns expected representation
    ✅ ChatMessage is deleted when ChatGroup is deleted (CASCADE)
    ✅ ChatMessage is deleted when sender (User) is deleted (CASCADE)
"""

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from communication.models import ChatGroup, ChatMember, ChatMessage
from courses.models import Course


# ===========================================================================
# ChatGroup
# ===========================================================================


@pytest.mark.django_db
class TestChatGroupModel:

    def test_create_chat_group_with_valid_course(self, course):
        """Signal auto-created a group; verify it exists with correct FK."""
        group = ChatGroup.objects.get(course=course)
        assert group.pk is not None
        assert group.course == course

    def test_chat_group_created_at_auto_set(self, chat_group):
        assert chat_group.created_at is not None

    def test_chat_group_str_contains_course_code(self, chat_group):
        assert "CS301" in str(chat_group)

    def test_one_group_per_course_raises_integrity_error(self, db, course):
        """A second ChatGroup for the same Course must raise IntegrityError."""
        with pytest.raises(IntegrityError):
            ChatGroup.objects.create(course=course)

    def test_chat_group_deleted_when_course_deleted(self, chat_group, course):
        """CASCADE: deleting the Course must also delete the ChatGroup."""
        group_pk = chat_group.pk
        course.delete()
        assert not ChatGroup.objects.filter(pk=group_pk).exists()

    def test_course_has_reverse_relation_to_chat_group(self, course, chat_group):
        """The related_name='chat_group' must work on the course instance."""
        assert course.chat_group == chat_group


# ===========================================================================
# ChatMember
# ===========================================================================


@pytest.mark.django_db
class TestChatMemberModel:

    def test_create_member_with_valid_group_and_user(self, chat_group, student_user):
        member = ChatMember.objects.create(group=chat_group, user=student_user)
        assert member.pk is not None

    def test_joined_at_auto_set(self, chat_group, student_user):
        member = ChatMember.objects.create(group=chat_group, user=student_user)
        assert member.joined_at is not None

    def test_uniqueness_constraint_raises_integrity_error(self, chat_group, student_user):
        """(group, user) pair must be unique."""
        ChatMember.objects.create(group=chat_group, user=student_user)
        with pytest.raises(IntegrityError):
            ChatMember.objects.create(group=chat_group, user=student_user)

    def test_get_or_create_is_idempotent(self, chat_group, student_user):
        m1, created1 = ChatMember.objects.get_or_create(group=chat_group, user=student_user)
        m2, created2 = ChatMember.objects.get_or_create(group=chat_group, user=student_user)
        assert m1.pk == m2.pk
        assert created1 is True
        assert created2 is False

    def test_same_user_can_join_different_groups(self, db, department, admin_user, student_user):
        """Uniqueness is scoped to (group, user) — same user in 2 groups is fine."""
        course_a = Course.objects.create(
            course_code="AA101",
            course_name="Course A",
            credit_hours=3,
            department=department,
            semester=1,
            created_by=admin_user,
        )
        course_b = Course.objects.create(
            course_code="BB101",
            course_name="Course B",
            credit_hours=3,
            department=department,
            semester=1,
            created_by=admin_user,
        )
        group_a = ChatGroup.objects.get(course=course_a)
        group_b = ChatGroup.objects.get(course=course_b)
        mem_a = ChatMember.objects.create(group=group_a, user=student_user)
        mem_b = ChatMember.objects.create(group=group_b, user=student_user)
        assert mem_a.pk != mem_b.pk

    def test_member_deleted_when_group_deleted(self, student_member, chat_group):
        member_pk = student_member.pk
        chat_group.delete()
        assert not ChatMember.objects.filter(pk=member_pk).exists()

    def test_member_deleted_when_user_deleted(self, student_member, student_user):
        member_pk = student_member.pk
        student_user.delete()
        assert not ChatMember.objects.filter(pk=member_pk).exists()

    def test_str_contains_group_and_user_ids(self, student_member):
        s = str(student_member)
        assert "group=" in s
        assert "user=" in s


# ===========================================================================
# ChatMessage
# ===========================================================================


@pytest.mark.django_db
class TestChatMessageModel:

    def test_create_message_with_valid_content(self, chat_group, student_user):
        msg = ChatMessage.objects.create(
            group=chat_group, sender=student_user, content="Hello!"
        )
        assert msg.pk is not None

    def test_created_at_auto_set(self, chat_group, student_user):
        msg = ChatMessage.objects.create(
            group=chat_group, sender=student_user, content="Hello!"
        )
        assert msg.created_at is not None

    def test_content_min_length_one_char_is_valid(self, chat_group, student_user):
        msg = ChatMessage(group=chat_group, sender=student_user, content="A")
        msg.full_clean()  # should not raise

    def test_content_max_length_2000_chars_is_valid(self, chat_group, student_user):
        long_content = "x" * 2000
        msg = ChatMessage(group=chat_group, sender=student_user, content=long_content)
        msg.full_clean()  # should not raise

    def test_content_empty_string_raises_validation_error(self, chat_group, student_user):
        msg = ChatMessage(group=chat_group, sender=student_user, content="")
        with pytest.raises(ValidationError):
            msg.full_clean()

    def test_content_exceeds_2000_chars_raises_validation_error(self, chat_group, student_user):
        too_long = "x" * 2001
        msg = ChatMessage(group=chat_group, sender=student_user, content=too_long)
        with pytest.raises(ValidationError):
            msg.full_clean()

    def test_ordering_newest_first(self, chat_group, student_user):
        """Model.Meta.ordering = ['-created_at'] — newest message comes first."""
        m1 = ChatMessage.objects.create(group=chat_group, sender=student_user, content="First")
        m2 = ChatMessage.objects.create(group=chat_group, sender=student_user, content="Second")
        qs = list(ChatMessage.objects.filter(group=chat_group))
        # m2 was created last → should be first due to ordering
        assert qs[0].pk == m2.pk
        assert qs[1].pk == m1.pk

    def test_message_deleted_when_group_deleted(self, chat_group, student_user):
        msg = ChatMessage.objects.create(
            group=chat_group, sender=student_user, content="bye"
        )
        msg_pk = msg.pk
        chat_group.delete()
        assert not ChatMessage.objects.filter(pk=msg_pk).exists()

    def test_message_deleted_when_sender_deleted(self, chat_group, student_user):
        msg = ChatMessage.objects.create(
            group=chat_group, sender=student_user, content="bye"
        )
        msg_pk = msg.pk
        student_user.delete()
        assert not ChatMessage.objects.filter(pk=msg_pk).exists()

    def test_str_contains_group_and_sender_ids(self, chat_group, student_user):
        msg = ChatMessage.objects.create(
            group=chat_group, sender=student_user, content="hey"
        )
        s = str(msg)
        assert "group=" in s
        assert "sender=" in s

    def test_messages_scoped_to_group(self, db, department, admin_user, student_user):
        """Messages from a different group must not appear in another group's queryset."""
        course_x = Course.objects.create(
            course_code="XX101",
            course_name="Course X",
            credit_hours=3,
            department=department,
            semester=1,
            created_by=admin_user,
        )
        group_x = ChatGroup.objects.get(course=course_x)
        ChatMember.objects.create(group=group_x, user=student_user)

        course_y = Course.objects.create(
            course_code="YY101",
            course_name="Course Y",
            credit_hours=3,
            department=department,
            semester=1,
            created_by=admin_user,
        )
        group_y = ChatGroup.objects.get(course=course_y)

        msg_x = ChatMessage.objects.create(group=group_x, sender=student_user, content="for X")
        msg_y = ChatMessage.objects.create(group=group_y, sender=student_user, content="for Y")

        assert ChatMessage.objects.filter(group=group_x).count() == 1
        assert ChatMessage.objects.filter(group=group_y).count() == 1
        assert not ChatMessage.objects.filter(group=group_x, pk=msg_y.pk).exists()
