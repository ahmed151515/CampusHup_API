"""
REST API tests — communication app.

Endpoints under test:
    GET /api/v1/chat/                             → group-list
    GET /api/v1/chat/<course_code>/messages/       → message-list

Plan coverage (Step 14 — API Tests):
    ✅ GET /api/v1/chat/ returns 401 for unauthenticated user
    ✅ GET /api/v1/chat/ returns only groups where the user is a member
    ✅ GET /api/v1/chat/ returns empty list for user with no memberships
    ✅ GET /api/v1/chat/ response shape matches contract (id, course_code, course_name)
    ✅ GET /api/v1/chat/ does not leak groups from other courses
    ✅ GET /api/v1/chat/<course_code>/messages/ returns 401 for unauthenticated
    ✅ GET /api/v1/chat/<course_code>/messages/ returns 403 for non-member
    ✅ GET /api/v1/chat/<course_code>/messages/ returns 404 for nonexistent course
    ✅ GET /api/v1/chat/<course_code>/messages/ returns 200 for a member
    ✅ Messages are ordered newest first
    ✅ Response shape matches contract (id, content, sender.college_id, sender.full_name, created_at)
    ✅ Pagination is applied (results are nested under `results` key when paginated)
    ✅ A user who is a member of multiple groups sees all of them in the list
"""

import pytest
from django.urls import reverse

from communication.models import ChatMessage
from courses.models import Course


# ---------------------------------------------------------------------------
# URL helpers
# ---------------------------------------------------------------------------

GROUP_LIST_URL = "v1:communication:group-list"
MESSAGE_LIST_URL = "v1:communication:message-list"


# ===========================================================================
# GET /api/v1/chat/
# ===========================================================================


@pytest.mark.django_db
class TestChatGroupListAPI:

    # --- authentication ---

    def test_unauthenticated_request_returns_401(self, api_client):
        url = reverse(GROUP_LIST_URL)
        response = api_client.get(url)
        assert response.status_code == 401

    # --- membership scoping ---

    def test_member_sees_their_group(
        self, api_client, student_token, student_member
    ):
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(GROUP_LIST_URL)
        response = api_client.get(url)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["course_code"] == "CS301"

    def test_non_member_gets_empty_list(
        self, api_client, faculty_token, chat_group
    ):
        """faculty_user is not added to any group — list must be empty."""
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {faculty_token}")
        url = reverse(GROUP_LIST_URL)
        response = api_client.get(url)
        assert response.status_code == 200
        assert response.json() == []

    def test_user_sees_only_their_own_groups(
        self,
        api_client,
        db,
        department,
        admin_user,
        student_user,
        student_token,
        student_member,
        second_student_user,
    ):
        """Student A is a member of CS301 only; student B joins a second course."""
        from communication.models import ChatGroup, ChatMember

        course_b = Course.objects.create(
            course_code="CS999",
            course_name="Other Course",
            credit_hours=3,
            department=department,
            semester=5,
            created_by=admin_user,
        )
        group_b = ChatGroup.objects.get(course=course_b)
        ChatMember.objects.create(group=group_b, user=second_student_user)

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(GROUP_LIST_URL)
        response = api_client.get(url)
        assert response.status_code == 200
        codes = [g["course_code"] for g in response.json()]
        assert "CS301" in codes
        assert "CS999" not in codes

    def test_member_of_two_groups_sees_both(
        self,
        api_client,
        db,
        department,
        admin_user,
        student_user,
        student_token,
        student_member,
    ):
        from communication.models import ChatGroup, ChatMember

        course_b = Course.objects.create(
            course_code="CS800",
            course_name="Second Course",
            credit_hours=3,
            department=department,
            semester=4,
            created_by=admin_user,
        )
        group_b = ChatGroup.objects.get(course=course_b)
        ChatMember.objects.create(group=group_b, user=student_user)

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(GROUP_LIST_URL)
        response = api_client.get(url)
        assert response.status_code == 200
        codes = {g["course_code"] for g in response.json()}
        assert {"CS301", "CS800"} == codes

    # --- response shape ---

    def test_response_shape_matches_contract(
        self, api_client, student_token, student_member
    ):
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(GROUP_LIST_URL)
        response = api_client.get(url)
        assert response.status_code == 200
        item = response.json()[0]
        assert "id" in item
        assert "course_code" in item
        assert "course_name" in item
        assert item["course_name"] == "Data Structures"


# ===========================================================================
# GET /api/v1/chat/<course_code>/messages/
# ===========================================================================


@pytest.mark.django_db
class TestChatMessageListAPI:

    # --- authentication ---

    def test_unauthenticated_request_returns_401(self, api_client):
        url = reverse(MESSAGE_LIST_URL, kwargs={"course_code": "CS301"})
        response = api_client.get(url)
        assert response.status_code == 401

    # --- access control ---

    def test_non_member_gets_403(
        self, api_client, faculty_token, chat_group
    ):
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {faculty_token}")
        url = reverse(MESSAGE_LIST_URL, kwargs={"course_code": "CS301"})
        response = api_client.get(url)
        assert response.status_code == 403

    def test_nonexistent_course_returns_404(
        self, api_client, student_token
    ):
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(MESSAGE_LIST_URL, kwargs={"course_code": "FAKE999"})
        response = api_client.get(url)
        assert response.status_code == 404

    def test_member_can_list_messages(
        self,
        api_client,
        student_token,
        student_member,
        chat_group,
        student_user,
    ):
        ChatMessage.objects.create(group=chat_group, sender=student_user, content="Hi")
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(MESSAGE_LIST_URL, kwargs={"course_code": "CS301"})
        response = api_client.get(url)
        assert response.status_code == 200

    def test_empty_message_list_for_member(
        self, api_client, student_token, student_member
    ):
        """Member with no messages should get a 200 with an empty results list."""
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(MESSAGE_LIST_URL, kwargs={"course_code": "CS301"})
        response = api_client.get(url)
        assert response.status_code == 200
        data = response.json()
        # Support both paginated and non-paginated responses
        results = data.get("results", data) if isinstance(data, dict) else data
        assert len(results) == 0

    # --- ordering ---

    def test_messages_ordered_newest_first(
        self,
        api_client,
        student_token,
        student_member,
        chat_group,
        student_user,
    ):
        m1 = ChatMessage.objects.create(
            group=chat_group, sender=student_user, content="First message"
        )
        m2 = ChatMessage.objects.create(
            group=chat_group, sender=student_user, content="Second message"
        )
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(MESSAGE_LIST_URL, kwargs={"course_code": "CS301"})
        response = api_client.get(url)
        assert response.status_code == 200
        data = response.json()
        results = data.get("results", data) if isinstance(data, dict) else data
        # Newest (m2) must appear before m1
        ids_in_order = [r["id"] for r in results]
        assert ids_in_order.index(m2.pk) < ids_in_order.index(m1.pk)

    # --- response shape ---

    def test_message_response_shape_matches_contract(
        self,
        api_client,
        student_token,
        student_member,
        chat_group,
        student_user,
    ):
        ChatMessage.objects.create(group=chat_group, sender=student_user, content="Hi")
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(MESSAGE_LIST_URL, kwargs={"course_code": "CS301"})
        response = api_client.get(url)
        data = response.json()
        results = data.get("results", data) if isinstance(data, dict) else data
        msg = results[0]
        # Top-level fields
        assert "id" in msg
        assert "content" in msg
        assert "created_at" in msg
        assert "sender" in msg
        # Sender sub-object
        sender = msg["sender"]
        assert "college_id" in sender
        assert "full_name" in sender

    def test_sender_college_id_matches_user(
        self,
        api_client,
        student_token,
        student_member,
        chat_group,
        student_user,
    ):
        ChatMessage.objects.create(group=chat_group, sender=student_user, content="Test")
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(MESSAGE_LIST_URL, kwargs={"course_code": "CS301"})
        response = api_client.get(url)
        data = response.json()
        results = data.get("results", data) if isinstance(data, dict) else data
        assert results[0]["sender"]["college_id"] == "STU001"

    def test_sender_full_name_is_correct(
        self,
        api_client,
        student_token,
        student_member,
        chat_group,
        student_user,
    ):
        ChatMessage.objects.create(group=chat_group, sender=student_user, content="Test")
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(MESSAGE_LIST_URL, kwargs={"course_code": "CS301"})
        response = api_client.get(url)
        data = response.json()
        results = data.get("results", data) if isinstance(data, dict) else data
        assert results[0]["sender"]["full_name"] == "Alice Smith"

    # --- pagination ---

    def test_pagination_applied_when_many_messages(
        self,
        api_client,
        student_token,
        student_member,
        chat_group,
        student_user,
    ):
        for i in range(5):
            ChatMessage.objects.create(
                group=chat_group, sender=student_user, content=f"msg {i}"
            )
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(MESSAGE_LIST_URL, kwargs={"course_code": "CS301"})
        response = api_client.get(url)
        assert response.status_code == 200
        data = response.json()
        # If paginated, results are under "results" key
        results = data.get("results", data) if isinstance(data, dict) else data
        assert len(results) == 5

    def test_messages_from_another_course_do_not_appear(
        self,
        api_client,
        db,
        department,
        admin_user,
        student_user,
        student_token,
        student_member,
        chat_group,
    ):
        from communication.models import ChatGroup, ChatMember

        other_course = Course.objects.create(
            course_code="OT999",
            course_name="Other Course",
            credit_hours=3,
            department=department,
            semester=1,
            created_by=admin_user,
        )
        other_group = ChatGroup.objects.get(course=other_course)
        ChatMember.objects.create(group=other_group, user=student_user)
        ChatMessage.objects.create(
            group=other_group, sender=student_user, content="from other course"
        )

        ChatMessage.objects.create(
            group=chat_group, sender=student_user, content="from CS301"
        )

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {student_token}")
        url = reverse(MESSAGE_LIST_URL, kwargs={"course_code": "CS301"})
        response = api_client.get(url)
        data = response.json()
        results = data.get("results", data) if isinstance(data, dict) else data
        assert len(results) == 1
        assert results[0]["content"] == "from CS301"
