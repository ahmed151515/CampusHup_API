# Quickstart Validation Guide: Faculty Dashboards & Instruction

This guide details end-to-end validation scenarios to verify all faculty dashboards and instruction workflows.

---

## 1. Prerequisites & Environment Setup

1. **Backend Server**: Ensure the Django backend is running at `http://127.0.0.1:8000/`.
   ```powershell
   & c:\Users\ahmed\Desktop\Projects\CampusHup_API\CampusHup_API\backend\.venv\Scripts\Activate.ps1
   python backend/manage.py runserver 127.0.0.1:8000
   ```
2. **Frontend Dev Server**: Ensure Vite is running.
   ```powershell
   cd frontend
   npm run dev
   ```
3. **Faculty Credentials**:
   - Username: `faculty_cs` (or faculty college ID `DR001`)
   - Password: `Password123!` (or active seeded faculty password)

---

## 2. Validation Scenarios

### Scenario 1: Faculty Dashboard Overview
1. Open browser to `http://localhost:5173/login`.
2. Log in with faculty credentials.
3. Verify automatic redirect to `/faculty/dashboard` (or `/`).
4. **Verification**:
   - Welcome banner displays the logged-in faculty member's name and department.
   - Assigned course cards appear with course code, name, and credit hours.
   - Summary statistics display counts for courses, materials, and quizzes.

---

### Scenario 2: Faculty Course Dashboard (`_v2`)
1. On the Faculty Dashboard, click "Open Course Dashboard" on any assigned course (e.g. `CS101`).
2. Verify URL is `/faculty/courses/CS101`.
3. **Verification**:
   - Hero header displays course metadata (title, code, department, description).
   - Metric cards display total materials, quizzes, and assignments.
   - Navigation tiles to **Manage Materials**, **Manage Quizzes**, **Assignments**, and **Attendance** are visible.
   - Non-implemented endpoints display clean unwired badges (per Constitution Rule II).

---

### Scenario 3: Manage Course Materials (PDF Upload & Deletion)
1. From the Course Dashboard, click **Manage Materials** (navigates to `/faculty/courses/CS101/materials`).
2. Click **Upload Material** to open the modal.
3. Enter title `"Lecture Notes: Introduction"`.
4. Select a sample `.pdf` file (< 50MB).
5. Click **Upload**.
6. **Verification**:
   - The new material appears in the table with its size and an indexing badge (`pending` or `completed`).
   - Clicking the file link opens or downloads the PDF.
   - Clicking **Delete** removes the item after confirmation.

---

### Scenario 4: Quiz & Question Builder
1. Navigate to `/faculty/courses/CS101/quizzes`.
2. Click **Create Quiz** (navigates to `/faculty/courses/CS101/quizzes/create`).
3. Enter Quiz title: `"Midterm Quiz 1"`, Duration: `30` minutes.
4. Click **Add Multiple Choice (MCQ)**:
   - Question: `"What is 2 + 2?"`
   - Choice 1: `"3"`
   - Choice 2: `"4"`
   - Choice 3: `"5"`
   - Choice 4: `"6"`
   - Select Choice 2 as correct.
   - Marks: `5`.
5. Click **Add Essay Question**:
   - Question: `"Explain the purpose of an operating system."`
   - Marks: `10`.
6. Verify total marks computes dynamically to `15`.
7. Click **Save Quiz**.
8. **Verification**:
   - Toast notification shows success.
   - Navigates back to quizzes list and the new quiz appears with `question_count: 2`.

---

### Scenario 5: Quiz Editing & Submission Lock
1. In the quizzes list, click **Edit** on an existing quiz.
2. Verify quiz questions load correctly with choice selections and marks.
3. Modify duration to `45` minutes and click **Save Changes**.
4. If the quiz has active student submissions, verify that an alert warning appears and submission locks prevent mutation.
