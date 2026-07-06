import datetime
from django.core.management.base import BaseCommand
from django.utils import timezone
from quiz.models import Quiz, Question, QuizSubmission, SubmissionAnswer
from courses.models import Course
from accounts.models import FacultyProfile, StudentProfile
from decimal import Decimal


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
                "question_type": "mcq",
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
                "question_type": "mcq",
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
                "question_type": "mcq",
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
                "question_type": "mcq",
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
                "question_type": "mcq",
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
                "question_type": "mcq",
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
                "question_type": "mcq",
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
                "question_type": "mcq",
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
                "question_type": "mcq",
            }
        ],
    },
    {
        "course_code": "cs301",
        "title": "OS Process Management Quiz",
        "description": "Essay quiz covering process scheduling, states, and threads.",
        "duration_minutes": 60,
        "questions": [
            {
                "text": "Explain the difference between a process and a thread, and how context switching works.",
                "order": 1,
                "marks": 5,
                "question_type": "essay",
            },
            {
                "text": "What is a deadlock? List the four necessary conditions for deadlock to occur.",
                "order": 2,
                "marks": 5,
                "question_type": "essay",
            }
        ]
    }
]


class Command(BaseCommand):
    help = "Seed quiz app with mock quizzes, questions, and submissions"

    def handle(self, *args, **options):
        faculty = FacultyProfile.objects.filter(user__college_id="dr001").first()
        if not faculty:
            self.stdout.write(
                self.style.ERROR("Faculty dr001 not found. Run seed --dev first.")
            )
            return

        quizzes = {}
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
            quizzes[quiz.title] = quiz
            self.stdout.write(
                self.style.SUCCESS(f"  Quiz: {quiz.title} ({course.course_code})")
            )

            for qst in qdata["questions"]:
                q_type = qst.get("question_type", "mcq")
                if q_type == "essay":
                    Question.objects.update_or_create(
                        quiz=quiz,
                        order=qst["order"],
                        defaults={
                            "question_type": "essay",
                            "text": qst["text"],
                            "marks": qst["marks"],
                            "choice_1": "",
                            "choice_2": "",
                            "choice_3": "",
                            "choice_4": "",
                            "correct_choice": None,
                        }
                    )
                else:
                    Question.objects.update_or_create(
                        quiz=quiz,
                        order=qst["order"],
                        defaults={
                            "question_type": "mcq",
                            "text": qst["text"],
                            "marks": qst["marks"],
                            "choice_1": qst["choice_1"],
                            "choice_2": qst["choice_2"],
                            "choice_3": qst["choice_3"],
                            "choice_4": qst["choice_4"],
                            "correct_choice": qst["correct_choice"],
                        }
                    )

        # --- Seed Submissions ---
        student_cs = StudentProfile.objects.filter(user__college_id="2022030001").first()
        student_cs2 = StudentProfile.objects.filter(user__college_id="2022030002").first()

        # 1. Seed MCQ Submission on Python Basics Quiz (CS101)
        python_quiz = quizzes.get("Python Basics Quiz")
        if python_quiz and student_cs:
            submission, created = QuizSubmission.objects.get_or_create(
                quiz=python_quiz,
                student=student_cs,
                defaults={
                    "started_at": timezone.now() - datetime.timedelta(minutes=15)
                },
            )
            if created or submission.submitted_at is None:
                answers = [
                    {"question_id": q.id, "selected_choice": q.correct_choice}
                    for q in python_quiz.questions.all()
                ]
                try:
                    submission.submit(answers)
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"  MCQ Submission seeded for student 2022030001 on '{python_quiz.title}'"
                        )
                    )
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f"  MCQ Submission skip: {e}"))

        # 2. Seed Essay Quiz Submissions on OS Process Management Quiz (CS301)
        os_quiz = quizzes.get("OS Process Management Quiz")
        if os_quiz:
            # Student 1: Partially graded (One graded, one pending)
            if student_cs:
                submission, created = QuizSubmission.objects.get_or_create(
                    quiz=os_quiz,
                    student=student_cs,
                    defaults={
                        "started_at": timezone.now() - datetime.timedelta(minutes=45)
                    }
                )
                if created or submission.submitted_at is None:
                    q_list = list(os_quiz.questions.order_by("order"))
                    if len(q_list) >= 2:
                        answers = [
                            {"question_id": q_list[0].id, "text_answer": "A process is a container that holds execution state and resources, while a thread is the unit of execution within it. Context switching saves process registers."},
                            {"question_id": q_list[1].id, "text_answer": "Deadlock happens when processes cannot proceed because they wait for each other. Conditions: mutual exclusion, hold and wait, no preemption, circular wait."}
                        ]
                        try:
                            submission.submit(answers)
                            # Now grade the first answer, leave the second one pending!
                            ans1 = submission.answers.filter(question=q_list[0]).first()
                            if ans1:
                                ans1.grading_status = SubmissionAnswer.STATUS_GRADED
                                ans1.score = Decimal("4.00")
                                ans1.feedback = "Good comparison, could explain context switching in more detail."
                                ans1.graded_by = faculty
                                ans1.save()
                            # Recalculate submission score
                            submission.score = submission.calculate_score()
                            submission.save()
                            self.stdout.write(
                                self.style.SUCCESS(
                                    f"  Essay Submission (partially graded) seeded for student 2022030001 on '{os_quiz.title}'"
                                )
                            )
                        except Exception as e:
                            self.stdout.write(self.style.WARNING(f"  Essay Submission 1 skip: {e}"))

            # Student 2: Fully graded essay submission
            if student_cs2:
                submission, created = QuizSubmission.objects.get_or_create(
                    quiz=os_quiz,
                    student=student_cs2,
                    defaults={
                        "started_at": timezone.now() - datetime.timedelta(minutes=50)
                    }
                )
                if created or submission.submitted_at is None:
                    q_list = list(os_quiz.questions.order_by("order"))
                    if len(q_list) >= 2:
                        answers = [
                            {"question_id": q_list[0].id, "text_answer": "Process: isolated memory, heavy switch. Thread: shared memory, light switch. Context switch stores registers and page tables."},
                            {"question_id": q_list[1].id, "text_answer": "Deadlock is a circular wait of resources. 4 conditions are: mutual exclusion, hold-and-wait, no preemption, and circular wait."}
                        ]
                        try:
                            submission.submit(answers)
                            # Grade both questions
                            ans1 = submission.answers.filter(question=q_list[0]).first()
                            if ans1:
                                ans1.grading_status = SubmissionAnswer.STATUS_GRADED
                                ans1.score = Decimal("5.00")
                                ans1.feedback = "Excellent description of differences!"
                                ans1.graded_by = faculty
                                ans1.save()
                            ans2 = submission.answers.filter(question=q_list[1]).first()
                            if ans2:
                                ans2.grading_status = SubmissionAnswer.STATUS_GRADED
                                ans2.score = Decimal("5.00")
                                ans2.feedback = "All 4 deadlock conditions are correct."
                                ans2.graded_by = faculty
                                ans2.save()
                            # Recalculate submission score
                            submission.score = submission.calculate_score()
                            submission.save()
                            self.stdout.write(
                                self.style.SUCCESS(
                                    f"  Essay Submission (fully graded) seeded for student 2022030002 on '{os_quiz.title}'"
                                )
                            )
                        except Exception as e:
                            self.stdout.write(self.style.WARNING(f"  Essay Submission 2 skip: {e}"))
