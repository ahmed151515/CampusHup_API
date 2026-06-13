from unittest.mock import patch
from django.test import TestCase
from quiz.models import Quiz, Question, QuizSubmission, SubmissionAnswer
from accounts.tests import make_department, make_admin, make_faculty, make_student
from contents.tests import make_course

class AIGradingIntegrationTests(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.faculty = make_faculty("DR_Q")
        self.student = make_student("STU_1")
        self.course = make_course(self.admin, self.dept, "QZ101")
        
        # Create Quiz
        self.quiz = Quiz.objects.create(
            course=self.course,
            title="Midterm",
            duration_minutes=60,
            created_by=self.faculty.faculty_profile
        )
        
        # Create Essay Question
        self.essay_q = Question.objects.create(
            quiz=self.quiz,
            question_type='essay',
            text="Explain distributed systems.",
            order=1,
            marks=10
        )
        
        self.submission = QuizSubmission.objects.create(
            quiz=self.quiz,
            student=self.student.student_profile
        )

    @patch('quiz.signals.transaction.on_commit', side_effect=lambda f: f())
    @patch('quiz.signals.threading.Thread.start')
    def test_essay_submission_triggers_grading_thread(self, mock_thread_start, mock_on_commit):
        answers = [
            {"question_id": self.essay_q.id, "text_answer": "Distributed systems are systems..."}
        ]
        
        # Mock sys.argv to bypass the 'is_testing' check in the signal
        import sys
        with patch('sys.argv', ['manage.py', 'runserver']), patch.dict('sys.modules'):
            sys.modules.pop('pytest', None)
            sys.modules.pop('_pytest', None)
            self.submission.submit(answers)
        
        # verify answer was created
        answer = self.submission.answers.first()
        self.assertEqual(answer.grading_status, SubmissionAnswer.STATUS_PENDING)
        self.assertTrue(mock_thread_start.called, "The background thread for grading was not started.")

    @patch('AI.RAG.grader.grader')
    def test_run_essay_grading_success(self, mock_grader):
        # Mock grader success
        mock_grader.return_value = {
            "status": "success",
            "data": {
                "score": 8.5,
                "feedback": "Good answer.",
                "referenced_sources": [{"file_name": "ch1.pdf", "page_number": 5}]
            }
        }
        
        answers = [
            {"question_id": self.essay_q.id, "text_answer": "Valid text"}
        ]
        self.submission.submit(answers)
        answer = self.submission.answers.first()
        
        from quiz.tasks import run_essay_grading
        run_essay_grading(answer.id)
        
        answer.refresh_from_db()
        self.assertEqual(answer.grading_status, SubmissionAnswer.STATUS_GRADED)
        self.assertEqual(float(answer.score), 8.5)
        self.assertIn("Good answer.", answer.feedback)
        self.assertEqual(len(answer.referenced_sources), 1)
        self.assertEqual(answer.referenced_sources[0]["file_name"], "ch1.pdf")

    @patch('AI.RAG.grader.grader')
    def test_run_essay_grading_failure(self, mock_grader):
        # Mock grader failure
        mock_grader.return_value = {
            "status": "error",
            "message": "AI offline"
        }
        
        answers = [
            {"question_id": self.essay_q.id, "text_answer": "Valid text"}
        ]
        self.submission.submit(answers)
        answer = self.submission.answers.first()
        
        from quiz.tasks import run_essay_grading
        run_essay_grading(answer.id)
        
        answer.refresh_from_db()
        self.assertEqual(answer.grading_status, SubmissionAnswer.STATUS_FAILED)
        self.assertEqual(answer.grading_error, "AI offline")
        self.assertIsNone(answer.score)
