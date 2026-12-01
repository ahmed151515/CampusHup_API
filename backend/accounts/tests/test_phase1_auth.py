from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.models import Department, User, AdminProfile
from unittest.mock import patch
from django.core.cache import cache
from django.core import mail

def make_dept() -> Department:
    dept, _ = Department.objects.get_or_create(code="05", defaults={"name": "Administration"})
    return dept

def make_admin(college_id: str = "ADMIN01", **kwargs) -> User:
    make_dept()
    data = {
        "college_id": college_id,
        "first_name": "Admin",
        "last_name": "User",
        "email": f"{college_id.lower()}@test.com",
    }
    data.update(kwargs)
    if "is_superuser" in data and data["is_superuser"]:
        return User.objects.create_superuser(**data)
    return User.objects.create_admin(data)

def make_student(college_id: str = "202601001", **kwargs) -> User:
    Department.objects.get_or_create(code="CS", defaults={"name": "Computer Science"})
    data = {
        "college_id": college_id,
        "first_name": "John",
        "last_name": "Doe",
        "email": f"{college_id}@student.test.com",
        "department_id": "CS",
        "student_profile": {"join_date_year": 2024},
    }
    data.update(kwargs)
    return User.objects.create_student(data)

def get_tokens(user: User) -> dict:
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }

def auth_header(user: User) -> dict:
    token = get_tokens(user)["access"]
    return {"HTTP_AUTHORIZATION": f"Bearer {token}"}

class AuthLoginTests(APITestCase):
    url = reverse("v1:auth-login")

    def setUp(self):
        self.admin = make_admin()
        self.admin.set_password("AdminPass123!")
        self.admin.save()
        self.valid_creds = {"college_id": "ADMIN01", "password": "AdminPass123!"}

    def test_valid_login_returns_200(self):
        response = self.client.post(self.url, self.valid_creds, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_valid_login_returns_access_and_refresh(self):
        response = self.client.post(self.url, self.valid_creds, format="json")
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_invalid_password_returns_401(self):
        creds = {"college_id": "ADMIN01", "password": "wrongpassword"}
        response = self.client.post(self.url, creds, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_unknown_college_id_returns_401(self):
        creds = {"college_id": "NOTEXIST", "password": "AdminPass123!"}
        response = self.client.post(self.url, creds, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class AuthRefreshLogoutTests(APITestCase):
    refresh_url = reverse("v1:auth-refresh")
    logout_url = reverse("v1:auth-logout")

    def setUp(self):
        self.admin = make_admin()
        self.tokens = get_tokens(self.admin)
        self.refresh_payload = {"refresh": self.tokens["refresh"]}

    def test_valid_refresh_returns_200(self):
        response = self.client.post(self.refresh_url, self.refresh_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_valid_refresh_returns_new_access(self):
        response = self.client.post(self.refresh_url, self.refresh_payload, format="json")
        self.assertIn("access", response.data)
        # SIMPLE_JWT rotate gives new refresh too
        self.assertIn("refresh", response.data)



    def test_valid_logout_returns_200(self):
        response = self.client.post(self.logout_url, self.refresh_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_logout_blacklists_token(self):
        self.client.post(self.logout_url, self.refresh_payload, format="json")
        response = self.client.post(self.refresh_url, self.refresh_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class PasswordResetTests(APITestCase):
    url = reverse("v1:auth-password-reset")

    def setUp(self):
        self.admin = make_admin()

    def test_password_reset_known_id_returns_200(self):
        response = self.client.post(self.url, {"college_id": self.admin.college_id}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_password_reset_unknown_id_returns_200(self):
        response = self.client.post(self.url, {"college_id": "NOTEXIST"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_password_reset_response_is_generic(self):
        response = self.client.post(self.url, {"college_id": self.admin.college_id}, format="json")
        self.assertEqual(
            response.data["detail"], 
            "If the account exists, a password reset email has been sent."
        )

    @patch("accounts.views.auth.uuid4")
    def test_password_reset_creates_cache_entry(self, mock_uuid):
        mock_uuid.return_value = "fixed-uuid-1234"
        self.client.post(self.url, {"college_id": self.admin.college_id}, format="json")
        cached_id = cache.get("rest_pass_fixed-uuid-1234")
        self.assertEqual(cached_id, self.admin.college_id)

    def test_password_reset_sends_email(self):
        self.client.post(self.url, {"college_id": self.admin.college_id}, format="json")
        self.assertEqual(len(mail.outbox), 1)

    def test_password_reset_email_subject(self):
        self.client.post(self.url, {"college_id": self.admin.college_id}, format="json")
        self.assertEqual(mail.outbox[0].subject, "CampusHub Password Reset")

    def test_password_reset_email_recipient(self):
        self.client.post(self.url, {"college_id": self.admin.college_id}, format="json")
        self.assertEqual(mail.outbox[0].to, [self.admin.email])


class PasswordResetConfirmTests(APITestCase):
    url = reverse("v1:auth-password-reset-confirm")

    def setUp(self):
        self.admin = make_admin()
        self.code = "test-reset-code"
        self.cache_key = f"rest_pass_{self.code}"
        cache.set(self.cache_key, self.admin.college_id, timeout=600)
        self.valid_payload = {"code": self.code, "password": "NewStrongPassword123!"}

    def test_confirm_valid_code_returns_200(self):
        response = self.client.post(self.url, self.valid_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_confirm_updates_password(self):
        self.client.post(self.url, self.valid_payload, format="json")
        login_url = reverse("v1:auth-login")
        response = self.client.post(login_url, {
            "college_id": self.admin.college_id, 
            "password": "NewStrongPassword123!"
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_confirm_deletes_cache_entry(self):
        self.client.post(self.url, self.valid_payload, format="json")
        self.assertIsNone(cache.get(self.cache_key))

    def test_confirm_blacklists_all_refresh_tokens(self):
        tokens = get_tokens(self.admin)
        refresh_payload = {"refresh": tokens["refresh"]}
        
        # Verify token works first
        refresh_url = reverse("v1:auth-refresh")
        resp = self.client.post(refresh_url, refresh_payload, format="json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

        # Do reset
        self.client.post(self.url, self.valid_payload, format="json")
        
        # Verify token blacklisted
        resp2 = self.client.post(refresh_url, refresh_payload, format="json")
        self.assertEqual(resp2.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_confirm_invalid_code_returns_400(self):
        payload = {"code": "wrong-code", "password": "NewStrongPassword123!"}
        response = self.client.post(self.url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_confirm_expired_code_returns_400(self):
        cache.delete(self.cache_key)
        response = self.client.post(self.url, self.valid_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_confirm_invalid_passwords_return_400(self):
        invalid_passwords = [
            ("too_short", "abc"),
            ("all_numeric", "12345678"),
            ("common", "password"),
            ("empty", ""),
        ]
        for label, pw in invalid_passwords:
            with self.subTest(case=label):
                payload = {"code": self.code, "password": pw}
                response = self.client.post(self.url, payload, format="json")
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class AdminProfileTests(APITestCase):

    def test_create_admin_creates_admin_profile(self):
        admin = make_admin("A001")
        self.assertTrue(hasattr(admin, "admin_profile"))
        self.assertIsNotNone(admin.admin_profile)

    def test_admin_profile_accessible_via_relation(self):
        admin = make_admin("A002")
        self.assertEqual(admin.profile, admin.admin_profile)

    def test_create_student_does_not_create_admin_profile(self):
        student = make_student("S001")
        self.assertFalse(AdminProfile.objects.filter(user=student).exists())

    def test_normal_admin_flags(self):
        admin = make_admin("A003", is_superuser=False)
        self.assertTrue(admin.is_staff)
        self.assertFalse(admin.is_superuser)

    def test_super_admin_flags(self):
        admin = make_admin("A004", is_superuser=True)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)

    def test_admin_role_is_set(self):
        admin = make_admin("A005")
        self.assertEqual(admin.role, "admin")


class PasswordPreservationTests(APITestCase):
    def setUp(self):
        self.dept = Department.objects.create(code="CS", name="Computer Science")

    def test_student_proxy_save_preserves_existing_password(self):
        from accounts.models import Student

        student = Student(
            college_id="202609001",
            first_name="Alice",
            last_name="Smith",
            email="alice@student.test.com",
            department=self.dept,
        )
        student.save()
        self.assertTrue(student.check_password("202609001"))

        student.set_password("MyNewSecret123!")
        student.save()
        student.refresh_from_db()
        self.assertTrue(student.check_password("MyNewSecret123!"))

        # Subsequent profile/name update via proxy .save() must not reset password
        student.first_name = "Alice-Updated"
        student.save()
        student.refresh_from_db()
        self.assertTrue(student.check_password("MyNewSecret123!"))
        self.assertFalse(student.check_password("202609001"))

    def test_create_user_uses_explicit_password_or_defaults_to_college_id(self):
        explicit = User.objects.create_user(
            role="student",
            college_id="202609002",
            password="ExplicitPassword123!",
            department=self.dept,
        )
        self.assertTrue(explicit.check_password("ExplicitPassword123!"))
        self.assertFalse(explicit.check_password("202609002"))

        default_pw = User.objects.create_user(
            role="student",
            college_id="202609003",
            department=self.dept,
        )
        self.assertTrue(default_pw.check_password("202609003"))
