# CampusHub API Index (Short)
Note: Routes omit `/api/v1`. Op IDs omit `api_v1_`. Links relative to workspace root.

### Built-in
- GET /api/schema/ | api_schema_retrieve | `SpectacularAPIView` (Built-in)

### [accounts/views/auth.py#L26](backend/accounts/views/auth.py#L26)
- POST /accounts/auth/login/ | accounts_auth_login_create | `AuthViewSet`
- POST /accounts/auth/logout/ | accounts_auth_logout_create | `AuthViewSet`
- POST /accounts/auth/password-reset/ | accounts_auth_password_reset_create | `AuthViewSet`
- POST /accounts/auth/password-reset/confirm/ | accounts_auth_password_reset_confirm_create | `AuthViewSet`
- POST /accounts/auth/refresh/ | accounts_auth_refresh_create | `AuthViewSet`

### [accounts/views/department.py#L11](backend/accounts/views/department.py#L11)
- GET /accounts/departments/ | accounts_departments_list | `DepartmentViewSet`
- POST /accounts/departments/ | accounts_departments_create | `DepartmentViewSet`
- GET /accounts/departments/{code}/ | accounts_departments_retrieve | `DepartmentViewSet`
- PUT /accounts/departments/{code}/ | accounts_departments_update | `DepartmentViewSet`
- PATCH /accounts/departments/{code}/ | accounts_departments_partial_update | `DepartmentViewSet`
- DELETE /accounts/departments/{code}/ | accounts_departments_destroy | `DepartmentViewSet`

### [accounts/views/faculty.py#L8](backend/accounts/views/faculty.py#L8)
- GET /accounts/faculty/ | accounts_faculty_list | `FacultyViewSet`
- POST /accounts/faculty/ | accounts_faculty_create | `FacultyViewSet`
- GET /accounts/faculty/{college_id}/ | accounts_faculty_retrieve | `FacultyViewSet`
- PUT /accounts/faculty/{college_id}/ | accounts_faculty_update | `FacultyViewSet`
- PATCH /accounts/faculty/{college_id}/ | accounts_faculty_partial_update | `FacultyViewSet`
- DELETE /accounts/faculty/{college_id}/ | accounts_faculty_destroy | `FacultyViewSet`

### [accounts/views/me.py#L11](backend/accounts/views/me.py#L11)
- GET /accounts/me/ | accounts_me_retrieve | `me`

### [accounts/views/student.py#L21](backend/accounts/views/student.py#L21)
- GET /accounts/students/ | accounts_students_list | `StudentViewSet`
- POST /accounts/students/ | accounts_students_create | `StudentViewSet`
- GET /accounts/students/{college_id}/ | accounts_students_retrieve | `StudentViewSet`
- PUT /accounts/students/{college_id}/ | accounts_students_update | `StudentViewSet`
- PATCH /accounts/students/{college_id}/ | accounts_students_partial_update | `StudentViewSet`
- DELETE /accounts/students/{college_id}/ | accounts_students_destroy | `StudentViewSet`
- PATCH /accounts/students/{college_id}/assign-curriculum/ | accounts_students_assign_curriculum_partial_update | `StudentViewSet`
- POST /accounts/students/{college_id}/refresh-gpa/ | accounts_students_refresh_gpa_create | `StudentViewSet`
- GET /accounts/students/me/curriculum/ | accounts_students_me_curriculum_retrieve | `StudentViewSet`
- GET /accounts/students/me/eligible-courses/ | accounts_students_me_eligible_courses_retrieve | `StudentViewSet`
- GET /accounts/students/me/graduation-audit/ | accounts_students_me_graduation_audit_retrieve | `StudentViewSet`

### [assignments/views.py#L108](backend/assignments/views.py#L108)
- GET /{course_code}/assignments/{assignment_pk}/submissions/ | assignments_submissions_list | `SubmissionViewSet`
- POST /{course_code}/assignments/{assignment_pk}/submissions/ | assignments_submissions_create | `SubmissionViewSet`
- GET /{course_code}/assignments/{assignment_pk}/submissions/{id}/ | assignments_submissions_retrieve | `SubmissionViewSet`
- PATCH /{course_code}/assignments/{assignment_pk}/submissions/{id}/ | assignments_submissions_partial_update | `SubmissionViewSet`
- PATCH /{course_code}/assignments/{assignment_pk}/submissions/{id}/grade/ | assignments_submissions_grade_partial_update | `SubmissionViewSet`

### [assignments/views.py#L25](backend/assignments/views.py#L25)
- GET /{course_code}/assignments/ | assignments_list | `AssignmentViewSet`
- POST /{course_code}/assignments/ | assignments_create | `AssignmentViewSet`
- GET /{course_code}/assignments/{id}/ | assignments_retrieve | `AssignmentViewSet`
- PUT /{course_code}/assignments/{id}/ | assignments_update | `AssignmentViewSet`
- PATCH /{course_code}/assignments/{id}/ | assignments_partial_update | `AssignmentViewSet`
- DELETE /{course_code}/assignments/{id}/ | assignments_destroy | `AssignmentViewSet`

### [attendances/view.py#L37](backend/attendances/view.py#L37)
- POST /{course_code}/attendance/mark_attendance/ | attendance_mark_attendance_create | `AttendanceViewSet`
- GET /{course_code}/attendance/me/ | attendance_me_retrieve | `AttendanceViewSet`
- GET /{course_code}/attendance/sessions/ | attendance_sessions_list | `AttendanceViewSet`
- POST /{course_code}/attendance/sessions/ | attendance_sessions_create | `AttendanceViewSet`
- GET /{course_code}/attendance/sessions/{session_id}/ | attendance_sessions_retrieve | `AttendanceViewSet`
- PATCH /{course_code}/attendance/sessions/{session_id}/extend/ | attendance_sessions_extend_partial_update | `AttendanceViewSet`
- GET /{course_code}/attendance/summary/ | attendance_summary_retrieve | `AttendanceViewSet`

### [communication/consumers.py#L38](backend/communication/consumers.py#L38)
- GET /ws/chat/{course_code}/ | chat_websocket_connect | `ChatConsumer`

### [communication/views.py#L12](backend/communication/views.py#L12)
- GET /chat/ | chat_list | `ChatGroupListView`
- POST /chatbot/advisor/ | chatbot_advisor_create | `ChatGroupListView`
- POST /chatbot/chat/ | chatbot_chat_create | `ChatGroupListView`

### [communication/views.py#L34](backend/communication/views.py#L34)
- GET /chat/{course_code}/messages/ | chat_messages_list | `ChatMessageListView`

### [contents/views.py#L13](backend/contents/views.py#L13)
- GET /{course_code}/contents/ | contents_list | `MaterialViewSet`
- POST /{course_code}/contents/ | contents_create | `MaterialViewSet`
- GET /{course_code}/contents/{id}/ | contents_retrieve | `MaterialViewSet`
- PUT /{course_code}/contents/{id}/ | contents_update | `MaterialViewSet`
- PATCH /{course_code}/contents/{id}/ | contents_partial_update | `MaterialViewSet`
- DELETE /{course_code}/contents/{id}/ | contents_destroy | `MaterialViewSet`

### [courses/views/course.py#L21](backend/courses/views/course.py#L21)
- GET /courses/ | courses_list | `CourseViewSet`
- POST /courses/ | courses_create | `CourseViewSet`
- GET /courses/{course_code}/ | courses_retrieve | `CourseViewSet`
- PUT /courses/{course_code}/ | courses_update | `CourseViewSet`
- PATCH /courses/{course_code}/ | courses_partial_update | `CourseViewSet`
- DELETE /courses/{course_code}/ | courses_destroy | `CourseViewSet`
- POST /courses/{course_code}/add-prerequisite/ | courses_add_prerequisite_create | `CourseViewSet`
- GET /courses/{course_code}/prerequisites/ | courses_prerequisites_retrieve | `CourseViewSet`
- DELETE /courses/{course_code}/remove-prerequisite/ | courses_remove_prerequisite_destroy | `CourseViewSet`
- GET /courses/eligible-courses/ | courses_eligible_courses_retrieve | `CourseViewSet`

### [courses/views/course_faculty.py#L12](backend/courses/views/course_faculty.py#L12)
- GET /courses/{course_course_code}/faculty/ | courses_faculty_list | `CourseFacultyViewSet`
- POST /courses/{course_course_code}/faculty/ | courses_faculty_create | `CourseFacultyViewSet`
- GET /courses/{course_course_code}/faculty/{id}/ | courses_faculty_retrieve | `CourseFacultyViewSet`
- PUT /courses/{course_course_code}/faculty/{id}/ | courses_faculty_update | `CourseFacultyViewSet`
- PATCH /courses/{course_course_code}/faculty/{id}/ | courses_faculty_partial_update | `CourseFacultyViewSet`
- DELETE /courses/{course_course_code}/faculty/{id}/ | courses_faculty_destroy | `CourseFacultyViewSet`
- PATCH /courses/{course_course_code}/faculty/{id}/deactivate/ | courses_faculty_deactivate_partial_update | `CourseFacultyViewSet`

### [courses/views/curriculum.py#L16](backend/courses/views/curriculum.py#L16)
- GET /courses/curriculum/ | courses_curriculum_list | `CurriculumViewSet`
- POST /courses/curriculum/ | courses_curriculum_create | `CurriculumViewSet`
- GET /courses/curriculum/{id}/ | courses_curriculum_retrieve | `CurriculumViewSet`
- PUT /courses/curriculum/{id}/ | courses_curriculum_update | `CurriculumViewSet`
- PATCH /courses/curriculum/{id}/ | courses_curriculum_partial_update | `CurriculumViewSet`
- DELETE /courses/curriculum/{id}/ | courses_curriculum_destroy | `CurriculumViewSet`

### [courses/views/curriculum.py#L23](backend/courses/views/curriculum.py#L23)
- GET /courses/curriculum/{curriculum_pk}/levels/ | courses_curriculum_levels_list | `CurriculumLevelViewSet`
- POST /courses/curriculum/{curriculum_pk}/levels/ | courses_curriculum_levels_create | `CurriculumLevelViewSet`
- GET /courses/curriculum/{curriculum_pk}/levels/{id}/ | courses_curriculum_levels_retrieve | `CurriculumLevelViewSet`
- PUT /courses/curriculum/{curriculum_pk}/levels/{id}/ | courses_curriculum_levels_update | `CurriculumLevelViewSet`
- PATCH /courses/curriculum/{curriculum_pk}/levels/{id}/ | courses_curriculum_levels_partial_update | `CurriculumLevelViewSet`
- DELETE /courses/curriculum/{curriculum_pk}/levels/{id}/ | courses_curriculum_levels_destroy | `CurriculumLevelViewSet`

### [courses/views/curriculum.py#L39](backend/courses/views/curriculum.py#L39)
- GET /courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/ | courses_curriculum_levels_slots_list | `CourseSlotViewSet`
- POST /courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/ | courses_curriculum_levels_slots_create | `CourseSlotViewSet`
- GET /courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/ | courses_curriculum_levels_slots_retrieve | `CourseSlotViewSet`
- PUT /courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/ | courses_curriculum_levels_slots_update | `CourseSlotViewSet`
- PATCH /courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/ | courses_curriculum_levels_slots_partial_update | `CourseSlotViewSet`
- DELETE /courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/ | courses_curriculum_levels_slots_destroy | `CourseSlotViewSet`
- POST /courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/eligible-courses/ | courses_curriculum_levels_slots_eligible_courses_create | `CourseSlotViewSet`
- DELETE /courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/eligible-courses/{course_code}/ | courses_curriculum_levels_slots_eligible_courses_destroy | `CourseSlotViewSet`

### [courses/views/enrollment.py#L11](backend/courses/views/enrollment.py#L11)
- GET /courses/enrollments/ | courses_enrollments_list | `EnrollmentViewSet`
- POST /courses/enrollments/ | courses_enrollments_create | `EnrollmentViewSet`
- GET /courses/enrollments/{id}/ | courses_enrollments_retrieve | `EnrollmentViewSet`
- PUT /courses/enrollments/{id}/ | courses_enrollments_update | `EnrollmentViewSet`
- PATCH /courses/enrollments/{id}/ | courses_enrollments_partial_update | `EnrollmentViewSet`
- DELETE /courses/enrollments/{id}/ | courses_enrollments_destroy | `EnrollmentViewSet`

### [quiz/views/quiz.py#L25](backend/quiz/views/quiz.py#L25)
- GET /{course_code}/quiz/ | quiz_list | `QuizViewSet`
- POST /{course_code}/quiz/ | quiz_create | `QuizViewSet`
- GET /{course_code}/quiz/{id}/ | quiz_retrieve | `QuizViewSet`
- PUT /{course_code}/quiz/{id}/ | quiz_update | `QuizViewSet`
- PATCH /{course_code}/quiz/{id}/ | quiz_partial_update | `QuizViewSet`
- DELETE /{course_code}/quiz/{id}/ | quiz_destroy | `QuizViewSet`
- POST /{course_code}/quiz/{id}/grade/ | quiz_grade_create | `QuizViewSet`
- GET /{course_code}/quiz/{id}/my-grade/ | quiz_my_grade_retrieve | `QuizViewSet`
- GET /{course_code}/quiz/{id}/submissions/ | quiz_submissions_list | `QuizViewSet`
- GET /{course_code}/quiz/{id}/submissions/{submission_id}/ | quiz_submissions_retrieve | `QuizViewSet`
- POST /{course_code}/quiz/{id}/submit/ | quiz_submit_create | `QuizViewSet`

