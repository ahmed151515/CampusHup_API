from django.utils import timezone
from django.db import IntegrityError
import datetime
from .base import AttendanceTestCase
from attendances.models import AttendanceSession, Attendance


class AttendanceSessionModelTests(AttendanceTestCase):

    def test_start_session_creates_valid_session(self):
        session = self.create_session()
        
        self.assertEqual(len(session.code), 6)
        self.assertRegex(session.code, r"^[0-9a-f]{6}$")
        expected_end = timezone.now() + datetime.timedelta(minutes=10)
        # Check tolerance (5 seconds)
        self.assertLess(abs((session.end_at - expected_end).total_seconds()), 5)
        
        self.assertEqual(session.created_by, self.faculty_profile)
        self.assertEqual(session.course, self.course)

    def test_extend_session_resets_end_at(self):
        session = self.create_session()
        
        # Manually backdate end_at to 5 minutes ago to prove it resets from NOW
        past_end_at = timezone.now() - datetime.timedelta(minutes=5)
        session.end_at = past_end_at
        session.save(update_fields=['end_at'])
        
        session.extend_session()
        session.refresh_from_db()
        
        self.assertGreater(session.end_at, past_end_at)
        
        expected_new_end = timezone.now() + datetime.timedelta(minutes=10)
        self.assertLess(abs((session.end_at - expected_new_end).total_seconds()), 5)

    def test_active_session_returns_true_expired_returns_false(self):
        active_session = self.create_session()
        self.assertTrue(active_session.is_active)
        
        expired_session = self.create_expired_session()
        self.assertFalse(expired_session.is_active)


