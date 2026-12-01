from unittest.mock import patch
from django.test import TestCase, override_settings
import tempfile
import os

from contents.models import Material
from contents.tests import make_department, make_admin, make_faculty, make_course, make_material

@override_settings(
    MEDIA_ROOT=tempfile.mkdtemp(),
    DEFAULT_FILE_STORAGE="django.core.files.storage.FileSystemStorage",
)
class AIIndexingIntegrationTests(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.faculty = make_faculty("DR_AI")
        self.course = make_course(self.admin, self.dept, "AI101")


    @patch('AI.RAG.build_index.build_course_index_from_bytes')
    def test_run_indexing_logic_success(self, mock_build_index):
        # Mock a successful return from the AI module
        mock_build_index.return_value = {"status": "success", "message": "Course index successfully initialized in Supabase", "total_chunks_processed": 10}
        
        material = make_material(self.course, self.faculty, title="AI Lecture")
        
        # Manually run the background function (bypassing the thread)
        from contents.signals import run_indexing
        run_indexing(material.id)
        
        args, kwargs = mock_build_index.call_args
        self.assertIsInstance(kwargs.get("pdf_bytes"), bytes)
        
        
        material.refresh_from_db()
        self.assertEqual(material.indexing_status, Material.STATUS_COMPLETED)
        self.assertIsNotNone(material.indexed_at)
        self.assertIsNone(material.indexing_error)

    @patch('AI.RAG.build_index.build_course_index_from_bytes')
    def test_run_indexing_logic_failure(self, mock_build_index):
        # Mock a failure
        mock_build_index.return_value = {"status": "error", "message": "Gemini API limit reached"}
        
        material = make_material(self.course, self.faculty, title="AI Lecture")
        
        from contents.signals import run_indexing
        run_indexing(material.id)
        
        material.refresh_from_db()
        self.assertEqual(material.indexing_status, Material.STATUS_FAILED)
        self.assertIn("Gemini", material.indexing_error)

    @patch('AI.RAG.build_index.build_course_index_from_bytes', side_effect=RuntimeError("S3 read error"))
    def test_run_indexing_unexpected_exception_marks_failed(self, _mock_build_index):
        material = make_material(self.course, self.faculty, title="Broken Lecture")

        from contents.signals import run_indexing
        run_indexing(material.id)

        material.refresh_from_db()
        self.assertEqual(material.indexing_status, Material.STATUS_FAILED)
        self.assertIn("S3 read error", material.indexing_error)
