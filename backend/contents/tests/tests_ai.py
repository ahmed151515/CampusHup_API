from unittest.mock import patch
from django.test import TestCase
from contents.models import Material
from contents.tests import make_department, make_admin, make_faculty, make_course, make_material

class AIIndexingIntegrationTests(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.faculty = make_faculty("DR_AI")
        self.course = make_course(self.admin, self.dept, "AI101")

    def test_material_creation_triggers_indexing_thread(self):
        material = make_material(self.course, self.faculty, title="AI Lecture")
        self.assertEqual(material.indexing_status, Material.STATUS_PENDING)

    @patch('AI.RAG.build_index.build_course_index')
    def test_run_indexing_logic_success(self, mock_build_index):
        # Mock a successful return from the AI module
        mock_build_index.return_value = {"status": "success", "message": "Course index successfully initialized in Supabase", "total_chunks_processed": 10}
        
        material = make_material(self.course, self.faculty, title="AI Lecture")
        
        # Manually run the background function (bypassing the thread)
        from contents.signals import run_indexing
        run_indexing(material.id)
        
        material.refresh_from_db()
        self.assertEqual(material.indexing_status, Material.STATUS_COMPLETED)
        self.assertIsNotNone(material.indexed_at)
        self.assertIsNone(material.indexing_error)

    @patch('AI.RAG.build_index.build_course_index')
    def test_run_indexing_logic_failure(self, mock_build_index):
        # Mock a failure
        mock_build_index.return_value = {"status": "error", "message": "Gemini API limit reached"}
        
        material = make_material(self.course, self.faculty, title="AI Lecture")
        
        from contents.signals import run_indexing
        run_indexing(material.id)
        
        material.refresh_from_db()
        self.assertEqual(material.indexing_status, Material.STATUS_FAILED)
        self.assertIn("Gemini", material.indexing_error)
