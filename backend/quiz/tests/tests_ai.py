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

    def test_essay_submission_triggers_grading_thread(self):
        answers = [
            {"question_id": self.essay_q.id, "text_answer": "Distributed systems are systems..."}
        ]
        
        self.submission.submit(answers)
        
        # verify answer was created and status is PENDING
        answer = self.submission.answers.first()
        self.assertEqual(answer.grading_status, SubmissionAnswer.STATUS_PENDING)

    @patch('AI.RAG.grader.grader')
    def test_run_essay_grading_success(self, mock_grader):
        # Mock grader success using EvaluationSchema keys
        mock_grader.return_value = {
            "status": "success",
            "data": {
                "assigned_score": 8.5,
                "max_score": 10.0,
                "rubric_justification": "Covered key distributed systems concepts.",
                "student_feedback": "Good answer. Review ch1.pdf - Slide 5 for details.",
                "referenced_sources": ["ch1.pdf - Slide 5"],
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
        self.assertEqual(answer.referenced_sources, ["ch1.pdf - Slide 5"])

    @patch('AI.RAG.grader.grader')
    def test_run_essay_grading_maps_evaluation_schema_model(self, mock_grader):
        from AI.RAG.grader import EvaluationSchema

        mock_grader.return_value = {
            "status": "success",
            "data": EvaluationSchema(
                assigned_score=9.0,
                max_score=10.0,
                rubric_justification="Accurate explanation.",
                referenced_sources=["Chapter-3-1.pdf - Slide 12"],
                student_feedback="Great job; review Chapter-3-1.pdf - Slide 12.",
            ),
        }

        self.submission.submit([{"question_id": self.essay_q.id, "text_answer": "Valid text"}])
        answer = self.submission.answers.first()

        from quiz.tasks import run_essay_grading
        run_essay_grading(answer.id)

        answer.refresh_from_db()
        self.submission.refresh_from_db()
        self.assertEqual(answer.grading_status, SubmissionAnswer.STATUS_GRADED)
        self.assertEqual(float(answer.score), 9.0)
        self.assertEqual(answer.feedback, "Great job; review Chapter-3-1.pdf - Slide 12.")
        self.assertEqual(answer.referenced_sources, ["Chapter-3-1.pdf - Slide 12"])
        self.assertEqual(float(self.submission.score), 9.0)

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
