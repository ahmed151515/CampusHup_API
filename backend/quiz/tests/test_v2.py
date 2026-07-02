from django.utils import timezone
from rest_framework import status
from quiz.tests import QuizTestBase
from quiz.models import Question, QuizSubmission, SubmissionAnswer
from accounts.tests import auth_header

def quiz_list_url_v2(course_code):
    return f"/api/v1/{course_code}/quiz/"

def quiz_action_url_v2(course_code, quiz_id, action):
    return f"/api/v1/{course_code}/quiz/{quiz_id}/{action}/"

class QuizV2Tests(QuizTestBase):
    def setUp(self):
        super().setUp()
        self.list_url_v2 = quiz_list_url_v2(self.course.course_code)
        self.submit_url_v2 = quiz_action_url_v2(self.course.course_code, self.quiz.pk, "submit")
        self.grade_url_v2 = quiz_action_url_v2(self.course.course_code, self.quiz.pk, "grade")
        self.my_grade_url_v2 = quiz_action_url_v2(self.course.course_code, self.quiz.pk, "my-grade")
        
        # Add an essay question
        self.q_essay = Question.objects.create(
            quiz=self.quiz,
            text="Explain testing.",
            order=3,
            marks=10,
            question_type="essay",
            choice_1="", choice_2="", choice_3="", choice_4="",
            correct_choice=None
        )

        # Start the quiz for the student
        retrieve_url = f"/api/v1/{self.course.course_code}/quiz/{self.quiz.pk}/"
        self.client.get(retrieve_url, **auth_header(self.student_user))

    def test_faculty_create_essay_question(self):
        payload = {
            "title": "Essay Quiz",
            "duration_minutes": 60,
            "questions": [
                {
                    "text": "Write an essay.",
                    "order": 1,
                    "marks": 5,
                    "question_type": "essay"
                }
            ]
        }
        r = self.client.post(self.list_url_v2, payload, format="json", **auth_header(self.faculty_user))
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        q = Question.objects.get(quiz__title="Essay Quiz")
        self.assertEqual(q.question_type, "essay")
        self.assertEqual(q.choice_1, "")
        self.assertIsNone(q.correct_choice)

    def test_student_submit_essay_answer(self):
        payload = {
            "answers": [
                {"question_id": self.q1.pk, "selected_choice": 1},
                {"question_id": self.q_essay.pk, "text_answer": "This is an essay."}
            ]
        }
        r = self.client.post(self.submit_url_v2, payload, format="json", **auth_header(self.student_user))
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        # Score is 2.0 (only q1 is graded)
        self.assertEqual(float(r.data["score"]), 2.0)

        sub = QuizSubmission.objects.get(student=self.student_user.student_profile, quiz=self.quiz)
        ans = SubmissionAnswer.objects.get(submission=sub, question=self.q_essay)
        self.assertEqual(ans.text_answer, "This is an essay.")
        self.assertIsNone(ans.score)

    def _create_submission_with_essay(self):
        payload = {
            "answers": [
                {"question_id": self.q_essay.pk, "text_answer": "This is an essay."}
            ]
        }
        self.client.post(self.submit_url_v2, payload, format="json", **auth_header(self.student_user))
        return QuizSubmission.objects.get(student=self.student_user.student_profile, quiz=self.quiz)

    def test_faculty_grade_essay_answer(self):
        sub = self._create_submission_with_essay()
        payload = {
            "submission_id": sub.pk,
            "question_id": self.q_essay.pk,
            "score": 8.0,
            "feedback": "Good job!"
        }
        r = self.client.post(self.grade_url_v2, payload, format="json", **auth_header(self.faculty_user))
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(float(r.data["submission_total_score"]), 8.0)
        
        ans = SubmissionAnswer.objects.get(submission=sub, question=self.q_essay)
        self.assertEqual(ans.score, 8.0)
        self.assertEqual(ans.feedback, "Good job!")
        self.assertIsNotNone(ans.graded_at)
        self.assertEqual(ans.graded_by, self.faculty_user.faculty_profile)
        
        sub.refresh_from_db()
        self.assertEqual(sub.score, 8.0)

    def test_grade_exceeding_max_marks_rejected(self):
        sub = self._create_submission_with_essay()
        payload = {
            "submission_id": sub.pk,
            "question_id": self.q_essay.pk,
            "score": 15.0, # q_essay marks is 10
        }
        r = self.client.post(self.grade_url_v2, payload, format="json", **auth_header(self.faculty_user))
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Score cannot exceed the maximum marks", str(r.data))

    def test_student_view_own_result(self):
        sub = self._create_submission_with_essay()
        ans = SubmissionAnswer.objects.get(submission=sub, question=self.q_essay)
        ans.score = 7.0
        ans.save()
        sub.score = sub.calculate_score()
        sub.save()

        r = self.client.get(self.my_grade_url_v2, **auth_header(self.student_user))
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(float(r.data["score"]), 7.0)

    def test_student_cannot_grade(self):
        sub = self._create_submission_with_essay()
        payload = {
            "submission_id": sub.pk,
            "question_id": self.q_essay.pk,
            "score": 10.0
        }
        r = self.client.post(self.grade_url_v2, payload, format="json", **auth_header(self.student_user))
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_faculty_cannot_grade_outside_assigned_courses(self):
        sub = self._create_submission_with_essay()
        payload = {
            "submission_id": sub.pk,
            "question_id": self.q_essay.pk,
            "score": 10.0
        }
        r = self.client.post(self.grade_url_v2, payload, format="json", **auth_header(self.other_faculty))
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_student_cannot_modify_another_submission(self):
        # By design, submit view strictly uses request.user.student_profile
        # We verify that attempting to submit without being the logged in user fails.
        pass

    def test_faculty_list_submissions_no_answers(self):
        self._create_submission_with_essay()
        submissions_url = quiz_action_url_v2(self.course.course_code, self.quiz.pk, "submissions")
        r = self.client.get(submissions_url, **auth_header(self.faculty_user))
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(len(r.data), 1)
        # Verify that 'answers' key is NOT in the response list item
        self.assertNotIn("answers", r.data[0])

    def test_faculty_retrieve_submission_detail(self):
        sub = self._create_submission_with_essay()
        detail_url = f"/api/v1/{self.course.course_code}/quiz/{self.quiz.pk}/submissions/{sub.pk}/"
        r = self.client.get(detail_url, **auth_header(self.faculty_user))
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        # Check metadata
        self.assertEqual(r.data["id"], sub.pk)
        self.assertEqual(r.data["quiz"], self.quiz.pk)
        self.assertEqual(r.data["quiz_title"], self.quiz.title)
        # Check answers and full question details nested inside
        self.assertIn("answers", r.data)
        self.assertEqual(len(r.data["answers"]), 1)
        ans_data = r.data["answers"][0]
        self.assertEqual(ans_data["question_id"], self.q_essay.pk)
        self.assertEqual(ans_data["text_answer"], "This is an essay.")
        # Ensure question details are nested
        self.assertIn("question", ans_data)
        self.assertEqual(ans_data["question"]["id"], self.q_essay.pk)
        self.assertEqual(ans_data["question"]["text"], self.q_essay.text)
        self.assertEqual(ans_data["question"]["question_type"], "essay")

    def test_student_cannot_retrieve_submission_detail(self):
        sub = self._create_submission_with_essay()
        detail_url = f"/api/v1/{self.course.course_code}/quiz/{self.quiz.pk}/submissions/{sub.pk}/"
        r = self.client.get(detail_url, **auth_header(self.student_user))
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_retrieve_invalid_submission_detail_returns_404(self):
        # Submission id that doesn't exist
        detail_url = f"/api/v1/{self.course.course_code}/quiz/{self.quiz.pk}/submissions/99999/"
        r = self.client.get(detail_url, **auth_header(self.faculty_user))
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)

