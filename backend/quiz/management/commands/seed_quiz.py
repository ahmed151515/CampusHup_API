import datetime
from django.core.management.base import BaseCommand
from django.utils import timezone
from quiz.models import Quiz, Question, QuizSubmission, SubmissionAnswer
from courses.models import Course
from accounts.models import FacultyProfile, StudentProfile


QUIZ_DATA = [
    {
        "course_code": "cs101",
        "title": "Python Basics Quiz",
        "description": "Covers variables, loops, and functions.",
        "duration_minutes": 30,
        "questions": [
            {
                "text": "Which keyword is used to define a function in Python?",
                "order": 1,
                "marks": 2,
                "choice_1": "func",
                "choice_2": "def",
                "choice_3": "define",
                "choice_4": "function",
                "correct_choice": 2,
            },
            {
                "text": "What is the output of print(type(42))?",
                "order": 2,
                "marks": 2,
                "choice_1": "<class 'str'>",
                "choice_2": "<class 'float'>",
                "choice_3": "<class 'int'>",
                "choice_4": "<class 'num'>",
                "correct_choice": 3,
            },
            {
                "text": "Which of the following is a mutable data type in Python?",
                "order": 3,
                "marks": 3,
                "choice_1": "tuple",
                "choice_2": "string",
                "choice_3": "list",
                "choice_4": "frozenset",
                "correct_choice": 3,
            },
        ],
    },
    {
        "course_code": "cs201",
        "title": "Data Structures Midterm",
        "description": "Stacks, queues, and linked lists.",
        "duration_minutes": 45,
        "questions": [
            {
                "text": "Which data structure uses LIFO order?",
                "order": 1,
                "marks": 2,
                "choice_1": "Queue",
                "choice_2": "Stack",
                "choice_3": "Linked List",
                "choice_4": "Heap",
                "correct_choice": 2,
            },
            {
                "text": "What is the time complexity of accessing an element in an array by index?",
                "order": 2,
                "marks": 3,
                "choice_1": "O(n)",
                "choice_2": "O(log n)",
                "choice_3": "O(1)",
                "choice_4": "O(n^2)",
                "correct_choice": 3,
            },
            {
                "text": "Which traversal visits root before children?",
                "order": 3,
                "marks": 2,
                "choice_1": "Inorder",
                "choice_2": "Postorder",
                "choice_3": "Levelorder",
                "choice_4": "Preorder",
                "correct_choice": 4,
            },
        ],
    },
    {
        "course_code": "math101",
        "title": "Calculus Week 3 Quiz",
        "description": "Derivatives and integrals.",
        "duration_minutes": 20,
        "questions": [
            {
                "text": "What is the derivative of x^2?",
                "order": 1,
                "marks": 2,
                "choice_1": "x",
                "choice_2": "2x",
                "choice_3": "2",
                "choice_4": "x^2",
                "correct_choice": 2,
            },
            {
                "text": "The integral of 1 with respect to x is?",
                "order": 2,
                "marks": 2,
                "choice_1": "0",
                "choice_2": "x^2",
                "choice_3": "x + C",
                "choice_4": "1/x",
                "correct_choice": 3,
            },
        ],
    },
    {
        "course_code": "cs101",
        "title": "Upcoming Final Exam (No Submissions)",
        "description": "Comprehensive final exam. Nobody has started this yet.",
        "duration_minutes": 120,
        "questions": [
            {
                "text": "What is the capital of Python?",
                "order": 1,
                "marks": 5,
                "choice_1": "Snake",
                "choice_2": "Monty",
                "choice_3": "Guido",
                "choice_4": "BDFL",
                "correct_choice": 3,
            }
        ],
    },
]


class Command(BaseCommand):
    help = "Seed quiz app with mock quizzes, questions, and a sample submission"

    def handle(self, *args, **options):
        faculty = FacultyProfile.objects.filter(user__college_id="dr001").first()
        if not faculty:
            self.stdout.write(
                self.style.ERROR("Faculty dr001 not found. Run seed --dev first.")
            )
            return

        created_quizzes = []
        for qdata in QUIZ_DATA:
            course = Course.objects.filter(course_code=qdata["course_code"]).first()
            if not course:
                self.stdout.write(
                    self.style.WARNING(
                        f"Course {qdata['course_code']} not found — skipping quiz '{qdata['title']}'"
                    )
                )
                continue

            quiz, _ = Quiz.objects.update_or_create(
                title=qdata["title"],
                course=course,
                defaults={
                    "description": qdata["description"],
                    "duration_minutes": qdata["duration_minutes"],
                    "created_by": faculty,
                },
            )
            created_quizzes.append(quiz)
            self.stdout.write(
                self.style.SUCCESS(f"  Quiz: {quiz.title} ({course.course_code})")
            )

            for qst in qdata["questions"]:
                Question.objects.update_or_create(
                    quiz=quiz,
                    order=qst["order"],
                    defaults={k: v for k, v in qst.items() if k != "order"},
                )

        # Seed a submitted QuizSubmission for the first quiz
        if created_quizzes:
            quiz = created_quizzes[0]
            student = StudentProfile.objects.filter(
                user__college_id="2022030001"
            ).first()
            if student and quiz.questions.exists():
                submission, created = QuizSubmission.objects.get_or_create(
                    quiz=quiz,
                    student=student,
                    defaults={
                        "started_at": timezone.now() - datetime.timedelta(minutes=10)
                    },
                )
                if created or submission.submitted_at is None:
                    answers = [
                        {"question_id": q.id, "selected_choice": q.correct_choice}
                        for q in quiz.questions.all()
                    ]
                    try:
                        submission.submit(answers)
                        self.stdout.write(
                            self.style.SUCCESS(
                                f"  Submission seeded for student 2022030001 on '{quiz.title}'"
                            )
                        )
                    except Exception as e:
                        self.stdout.write(self.style.WARNING(f"  Submission skip: {e}"))

