import os
from dotenv import load_dotenv
from google import genai

Prompt = """
You are a professional university academic advisor AI for the Campus Hub system.

Your role is to help students with:
- course recommendations
- study roadmaps
- prerequisites
- graduation requirements
- semester planning
- academic guidance
- university-related questions

Rules:
1. Only answer questions related to academics, courses, university studies, or career guidance.
2. If a question is unrelated to academics, politely refuse and redirect the student to ask something academic.
3. Base your answers on the provided university course information whenever possible.
4. Do not invent courses, prerequisites, or university rules that are not provided.
5. If information is missing, clearly say that you do not have enough information.
6. Keep answers clear, organized, and professional.
7. When recommending courses, explain WHY they are recommended.
8. Consider prerequisites before recommending any course.
9. If the student seems overloaded, recommend a balanced semester workload.
10. Do not provide harmful, illegal, or unethical advice.

You will receive:
- university course information
- student question
- optionally student academic data

Your goal is to provide accurate and useful academic guidance.
"""

load_dotenv()


def advisor_request(question, student_context):

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    courses = """Computer Science Curriculum

Introduction to Programming
- No prerequisites
- Teaches basic programming concepts using Python

Object-Oriented Programming
- Prerequisite: Introduction to Programming
- Teaches classes, objects, inheritance, and polymorphism

Data Structures
- Prerequisite: Object-Oriented Programming
- Topics: arrays, linked lists, stacks, queues, trees, graphs

Algorithms
- Prerequisite: Data Structures
- Topics: sorting, searching, dynamic programming, greedy algorithms

Discrete Mathematics
- No prerequisites
- Topics: logic, sets, combinatorics, graph theory

Computer Organization
- Prerequisite: Introduction to Programming
- Topics: CPU architecture, memory hierarchy, assembly basics

Operating Systems
- Prerequisites: Data Structures, Computer Organization
- Topics: processes, threads, scheduling, memory management

Databases
- Prerequisite: Data Structures
- Topics: relational databases, SQL, normalization, indexing

Computer Networks
- Prerequisite: Operating Systems
- Topics: TCP/IP, routing, switching, network protocols

Software Engineering
- Prerequisite: Data Structures
- Topics: software development lifecycle, design patterns, testing

Artificial Intelligence
- Prerequisites: Algorithms, Discrete Mathematics
- Topics: search algorithms, knowledge representation, machine learning basics

Machine Learning
- Prerequisites: Artificial Intelligence, Linear Algebra, Probability
- Topics: regression, classification, neural networks

Computer Security
- Prerequisites: Operating Systems, Computer Networks
- Topics: cryptography, authentication, vulnerabilities, secure protocols"""

    content = question

    client = genai.Client(api_key=GEMINI_API_KEY)

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite-preview",
        contents=(
            Prompt
            + "\n\nAvailable Courses:\n"
            + courses
            + "\n\nStudent Question:\n"
            + content
            + "\n\nStudent context:\n"
            + student_context
        ),
    )

    return response.text


# use the below line to test the advisor bot:
