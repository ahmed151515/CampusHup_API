# CampusHub API Endpoints Index

This file is a comprehensive index of all CampusHub API endpoints, mapping HTTP routes and Operation IDs to their documentation in `backend_endpoints.md` and their real implementation files/classes in the Django codebase.

## Table of Contents
- [Accounts Endpoints](#accounts-endpoints) (29)
- [Assignments Endpoints](#assignments-endpoints) (11)
- [Attendances Endpoints](#attendances-endpoints) (7)
- [Communication Endpoints](#communication-endpoints) (5)
- [Contents Endpoints](#contents-endpoints) (6)
- [Courses Endpoints](#courses-endpoints) (43)
- [Quiz Endpoints](#quiz-endpoints) (11)
- [Schema Endpoints](#schema-endpoints) (1)

---

## Accounts Endpoints

| Method | Route | Operation ID | View / Class | Documentation Link |
|---|---|---|---|---|
| **`POST`** | `/api/v1/accounts/auth/login/` | `api_v1_accounts_auth_login_create` | [`AuthViewSet`](./backend/accounts/views/auth.py#L26) | [`backend_endpoints.md#L2063-L2118`](./backend_endpoints.md#L2063-L2118) |
| **`POST`** | `/api/v1/accounts/auth/logout/` | `api_v1_accounts_auth_logout_create` | [`AuthViewSet`](./backend/accounts/views/auth.py#L26) | [`backend_endpoints.md#L2123-L2159`](./backend_endpoints.md#L2123-L2159) |
| **`POST`** | `/api/v1/accounts/auth/password-reset/` | `api_v1_accounts_auth_password_reset_create` | [`AuthViewSet`](./backend/accounts/views/auth.py#L26) | [`backend_endpoints.md#L2164-L2207`](./backend_endpoints.md#L2164-L2207) |
| **`POST`** | `/api/v1/accounts/auth/password-reset/confirm/` | `api_v1_accounts_auth_password_reset_confirm_create` | [`AuthViewSet`](./backend/accounts/views/auth.py#L26) | [`backend_endpoints.md#L2212-L2258`](./backend_endpoints.md#L2212-L2258) |
| **`POST`** | `/api/v1/accounts/auth/refresh/` | `api_v1_accounts_auth_refresh_create` | [`AuthViewSet`](./backend/accounts/views/auth.py#L26) | [`backend_endpoints.md#L2263-L2310`](./backend_endpoints.md#L2263-L2310) |
| **`GET`** | `/api/v1/accounts/departments/` | `api_v1_accounts_departments_list` | [`DepartmentViewSet`](./backend/accounts/views/department.py#L11) | [`backend_endpoints.md#L2315-L2336`](./backend_endpoints.md#L2315-L2336) |
| **`POST`** | `/api/v1/accounts/departments/` | `api_v1_accounts_departments_create` | [`DepartmentViewSet`](./backend/accounts/views/department.py#L11) | [`backend_endpoints.md#L2339-L2394`](./backend_endpoints.md#L2339-L2394) |
| **`GET`** | `/api/v1/accounts/departments/{code}/` | `api_v1_accounts_departments_retrieve` | [`DepartmentViewSet`](./backend/accounts/views/department.py#L11) | [`backend_endpoints.md#L2399-L2427`](./backend_endpoints.md#L2399-L2427) |
| **`PUT`** | `/api/v1/accounts/departments/{code}/` | `api_v1_accounts_departments_update` | [`DepartmentViewSet`](./backend/accounts/views/department.py#L11) | [`backend_endpoints.md#L2430-L2494`](./backend_endpoints.md#L2430-L2494) |
| **`PATCH`** | `/api/v1/accounts/departments/{code}/` | `api_v1_accounts_departments_partial_update` | [`DepartmentViewSet`](./backend/accounts/views/department.py#L11) | [`backend_endpoints.md#L2497-L2561`](./backend_endpoints.md#L2497-L2561) |
| **`DELETE`** | `/api/v1/accounts/departments/{code}/` | `api_v1_accounts_departments_destroy` | [`DepartmentViewSet`](./backend/accounts/views/department.py#L11) | [`backend_endpoints.md#L2564-L2585`](./backend_endpoints.md#L2564-L2585) |
| **`GET`** | `/api/v1/accounts/faculty/` | `api_v1_accounts_faculty_list` | [`FacultyViewSet`](./backend/accounts/views/faculty.py#L8) | [`backend_endpoints.md#L2590-L2615`](./backend_endpoints.md#L2590-L2615) |
| **`POST`** | `/api/v1/accounts/faculty/` | `api_v1_accounts_faculty_create` | [`FacultyViewSet`](./backend/accounts/views/faculty.py#L8) | [`backend_endpoints.md#L2618-L2681`](./backend_endpoints.md#L2618-L2681) |
| **`GET`** | `/api/v1/accounts/faculty/{college_id}/` | `api_v1_accounts_faculty_retrieve` | [`FacultyViewSet`](./backend/accounts/views/faculty.py#L8) | [`backend_endpoints.md#L2686-L2718`](./backend_endpoints.md#L2686-L2718) |
| **`PUT`** | `/api/v1/accounts/faculty/{college_id}/` | `api_v1_accounts_faculty_update` | [`FacultyViewSet`](./backend/accounts/views/faculty.py#L8) | [`backend_endpoints.md#L2721-L2793`](./backend_endpoints.md#L2721-L2793) |
| **`PATCH`** | `/api/v1/accounts/faculty/{college_id}/` | `api_v1_accounts_faculty_partial_update` | [`FacultyViewSet`](./backend/accounts/views/faculty.py#L8) | [`backend_endpoints.md#L2796-L2868`](./backend_endpoints.md#L2796-L2868) |
| **`DELETE`** | `/api/v1/accounts/faculty/{college_id}/` | `api_v1_accounts_faculty_destroy` | [`FacultyViewSet`](./backend/accounts/views/faculty.py#L8) | [`backend_endpoints.md#L2871-L2892`](./backend_endpoints.md#L2871-L2892) |
| **`GET`** | `/api/v1/accounts/me/` | `api_v1_accounts_me_retrieve` | [`me`](./backend/accounts/views/me.py#L11) | [`backend_endpoints.md#L2897-L2948`](./backend_endpoints.md#L2897-L2948) |
| **`GET`** | `/api/v1/accounts/students/` | `api_v1_accounts_students_list` | [`StudentViewSet`](./backend/accounts/views/student.py#L21) | [`backend_endpoints.md#L2953-L2983`](./backend_endpoints.md#L2953-L2983) |
| **`POST`** | `/api/v1/accounts/students/` | `api_v1_accounts_students_create` | [`StudentViewSet`](./backend/accounts/views/student.py#L21) | [`backend_endpoints.md#L2986-L3069`](./backend_endpoints.md#L2986-L3069) |
| **`GET`** | `/api/v1/accounts/students/{college_id}/` | `api_v1_accounts_students_retrieve` | [`StudentViewSet`](./backend/accounts/views/student.py#L21) | [`backend_endpoints.md#L3074-L3111`](./backend_endpoints.md#L3074-L3111) |
| **`PUT`** | `/api/v1/accounts/students/{college_id}/` | `api_v1_accounts_students_update` | [`StudentViewSet`](./backend/accounts/views/student.py#L21) | [`backend_endpoints.md#L3114-L3206`](./backend_endpoints.md#L3114-L3206) |
| **`PATCH`** | `/api/v1/accounts/students/{college_id}/` | `api_v1_accounts_students_partial_update` | [`StudentViewSet`](./backend/accounts/views/student.py#L21) | [`backend_endpoints.md#L3209-L3301`](./backend_endpoints.md#L3209-L3301) |
| **`DELETE`** | `/api/v1/accounts/students/{college_id}/` | `api_v1_accounts_students_destroy` | [`StudentViewSet`](./backend/accounts/views/student.py#L21) | [`backend_endpoints.md#L3304-L3325`](./backend_endpoints.md#L3304-L3325) |
| **`PATCH`** | `/api/v1/accounts/students/{college_id}/assign-curriculum/` | `api_v1_accounts_students_assign_curriculum_partial_update` | [`StudentViewSet`](./backend/accounts/views/student.py#L21) | [`backend_endpoints.md#L3330-L3386`](./backend_endpoints.md#L3330-L3386) |
| **`POST`** | `/api/v1/accounts/students/{college_id}/refresh-gpa/` | `api_v1_accounts_students_refresh_gpa_create` | [`StudentViewSet`](./backend/accounts/views/student.py#L21) | [`backend_endpoints.md#L3391-L3419`](./backend_endpoints.md#L3391-L3419) |
| **`GET`** | `/api/v1/accounts/students/me/curriculum/` | `api_v1_accounts_students_me_curriculum_retrieve` | [`StudentViewSet`](./backend/accounts/views/student.py#L21) | [`backend_endpoints.md#L3424-L3461`](./backend_endpoints.md#L3424-L3461) |
| **`GET`** | `/api/v1/accounts/students/me/eligible-courses/` | `api_v1_accounts_students_me_eligible_courses_retrieve` | [`StudentViewSet`](./backend/accounts/views/student.py#L21) | [`backend_endpoints.md#L3466-L3492`](./backend_endpoints.md#L3466-L3492) |
| **`GET`** | `/api/v1/accounts/students/me/graduation-audit/` | `api_v1_accounts_students_me_graduation_audit_retrieve` | [`StudentViewSet`](./backend/accounts/views/student.py#L21) | [`backend_endpoints.md#L3497-L3524`](./backend_endpoints.md#L3497-L3524) |

### Details

#### `POST` /api/v1/accounts/auth/login/
**Summary:** User Login

- **Operation ID:** `api_v1_accounts_auth_login_create`
- **Documentation:** [`backend_endpoints.md#L2063-L2118`](./backend_endpoints.md#L2063-L2118)
- **View/Handler/Consumer:** [`AuthViewSet`](./backend/accounts/views/auth.py#L26) (Lines 26-118)
- **Serializer:** *None / Direct response*
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** *Default / Public*

---

#### `POST` /api/v1/accounts/auth/logout/
**Summary:** User Logout

- **Operation ID:** `api_v1_accounts_auth_logout_create`
- **Documentation:** [`backend_endpoints.md#L2123-L2159`](./backend_endpoints.md#L2123-L2159)
- **View/Handler/Consumer:** [`AuthViewSet`](./backend/accounts/views/auth.py#L26) (Lines 26-118)
- **Serializer:** *None / Direct response*
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** *Default / Public*

---

#### `POST` /api/v1/accounts/auth/password-reset/
**Summary:** Request Password Reset Link

- **Operation ID:** `api_v1_accounts_auth_password_reset_create`
- **Documentation:** [`backend_endpoints.md#L2164-L2207`](./backend_endpoints.md#L2164-L2207)
- **View/Handler/Consumer:** [`AuthViewSet`](./backend/accounts/views/auth.py#L26) (Lines 26-118)
- **Serializer:** *None / Direct response*
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** *Default / Public*

---

#### `POST` /api/v1/accounts/auth/password-reset/confirm/
**Summary:** Confirm Password Reset

- **Operation ID:** `api_v1_accounts_auth_password_reset_confirm_create`
- **Documentation:** [`backend_endpoints.md#L2212-L2258`](./backend_endpoints.md#L2212-L2258)
- **View/Handler/Consumer:** [`AuthViewSet`](./backend/accounts/views/auth.py#L26) (Lines 26-118)
- **Serializer:** *None / Direct response*
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** *Default / Public*

---

#### `POST` /api/v1/accounts/auth/refresh/
**Summary:** Refresh Access Token

- **Operation ID:** `api_v1_accounts_auth_refresh_create`
- **Documentation:** [`backend_endpoints.md#L2263-L2310`](./backend_endpoints.md#L2263-L2310)
- **View/Handler/Consumer:** [`AuthViewSet`](./backend/accounts/views/auth.py#L26) (Lines 26-118)
- **Serializer:** *None / Direct response*
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** *Default / Public*

---

#### `GET` /api/v1/accounts/departments/
**Summary:** List all departments

- **Operation ID:** `api_v1_accounts_departments_list`
- **Documentation:** [`backend_endpoints.md#L2315-L2336`](./backend_endpoints.md#L2315-L2336)
- **View/Handler/Consumer:** [`DepartmentViewSet`](./backend/accounts/views/department.py#L11) (Lines 11-45)
- **Serializer(s):** [`DepartmentCourseSerializer`](./backend/accounts/serializers.py#L130) (Lines 130-162), [`DepartmentSerializer`](./backend/accounts/serializers.py#L5) (Lines 5-10)
- **Primary Model:** [`Department`](./backend/accounts/models.py#L39) (Lines 39-47)
- **Permissions:** [`IsAdminOrReadOnly`](./backend/accounts/permissions.py#L5)

---

#### `POST` /api/v1/accounts/departments/
**Summary:** Create a department

- **Operation ID:** `api_v1_accounts_departments_create`
- **Documentation:** [`backend_endpoints.md#L2339-L2394`](./backend_endpoints.md#L2339-L2394)
- **View/Handler/Consumer:** [`DepartmentViewSet`](./backend/accounts/views/department.py#L11) (Lines 11-45)
- **Serializer(s):** [`DepartmentCourseSerializer`](./backend/accounts/serializers.py#L130) (Lines 130-162), [`DepartmentSerializer`](./backend/accounts/serializers.py#L5) (Lines 5-10)
- **Primary Model:** [`Department`](./backend/accounts/models.py#L39) (Lines 39-47)
- **Permissions:** [`IsAdminOrReadOnly`](./backend/accounts/permissions.py#L5)

---

#### `GET` /api/v1/accounts/departments/{code}/
**Summary:** Retrieve a department

- **Operation ID:** `api_v1_accounts_departments_retrieve`
- **Documentation:** [`backend_endpoints.md#L2399-L2427`](./backend_endpoints.md#L2399-L2427)
- **View/Handler/Consumer:** [`DepartmentViewSet`](./backend/accounts/views/department.py#L11) (Lines 11-45)
- **Serializer(s):** [`DepartmentCourseSerializer`](./backend/accounts/serializers.py#L130) (Lines 130-162), [`DepartmentSerializer`](./backend/accounts/serializers.py#L5) (Lines 5-10)
- **Primary Model:** [`Department`](./backend/accounts/models.py#L39) (Lines 39-47)
- **Permissions:** [`IsAdminOrReadOnly`](./backend/accounts/permissions.py#L5)

---

#### `PUT` /api/v1/accounts/departments/{code}/
**Summary:** Fully replace a department

- **Operation ID:** `api_v1_accounts_departments_update`
- **Documentation:** [`backend_endpoints.md#L2430-L2494`](./backend_endpoints.md#L2430-L2494)
- **View/Handler/Consumer:** [`DepartmentViewSet`](./backend/accounts/views/department.py#L11) (Lines 11-45)
- **Serializer(s):** [`DepartmentCourseSerializer`](./backend/accounts/serializers.py#L130) (Lines 130-162), [`DepartmentSerializer`](./backend/accounts/serializers.py#L5) (Lines 5-10)
- **Primary Model:** [`Department`](./backend/accounts/models.py#L39) (Lines 39-47)
- **Permissions:** [`IsAdminOrReadOnly`](./backend/accounts/permissions.py#L5)

---

#### `PATCH` /api/v1/accounts/departments/{code}/
**Summary:** Partially update a department

- **Operation ID:** `api_v1_accounts_departments_partial_update`
- **Documentation:** [`backend_endpoints.md#L2497-L2561`](./backend_endpoints.md#L2497-L2561)
- **View/Handler/Consumer:** [`DepartmentViewSet`](./backend/accounts/views/department.py#L11) (Lines 11-45)
- **Serializer(s):** [`DepartmentCourseSerializer`](./backend/accounts/serializers.py#L130) (Lines 130-162), [`DepartmentSerializer`](./backend/accounts/serializers.py#L5) (Lines 5-10)
- **Primary Model:** [`Department`](./backend/accounts/models.py#L39) (Lines 39-47)
- **Permissions:** [`IsAdminOrReadOnly`](./backend/accounts/permissions.py#L5)

---

#### `DELETE` /api/v1/accounts/departments/{code}/
**Summary:** Delete a department

- **Operation ID:** `api_v1_accounts_departments_destroy`
- **Documentation:** [`backend_endpoints.md#L2564-L2585`](./backend_endpoints.md#L2564-L2585)
- **View/Handler/Consumer:** [`DepartmentViewSet`](./backend/accounts/views/department.py#L11) (Lines 11-45)
- **Serializer(s):** [`DepartmentCourseSerializer`](./backend/accounts/serializers.py#L130) (Lines 130-162), [`DepartmentSerializer`](./backend/accounts/serializers.py#L5) (Lines 5-10)
- **Primary Model:** [`Department`](./backend/accounts/models.py#L39) (Lines 39-47)
- **Permissions:** [`IsAdminOrReadOnly`](./backend/accounts/permissions.py#L5)

---

#### `GET` /api/v1/accounts/faculty/
**Summary:** List all faculty members

- **Operation ID:** `api_v1_accounts_faculty_list`
- **Documentation:** [`backend_endpoints.md#L2590-L2615`](./backend_endpoints.md#L2590-L2615)
- **View/Handler/Consumer:** [`FacultyViewSet`](./backend/accounts/views/faculty.py#L8) (Lines 8-34)
- **Serializer(s):** [`FacultySerializer`](./backend/accounts/serializers.py#L88) (Lines 88-108)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `POST` /api/v1/accounts/faculty/
**Summary:** Create a new faculty member

- **Operation ID:** `api_v1_accounts_faculty_create`
- **Documentation:** [`backend_endpoints.md#L2618-L2681`](./backend_endpoints.md#L2618-L2681)
- **View/Handler/Consumer:** [`FacultyViewSet`](./backend/accounts/views/faculty.py#L8) (Lines 8-34)
- **Serializer(s):** [`FacultySerializer`](./backend/accounts/serializers.py#L88) (Lines 88-108)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `GET` /api/v1/accounts/faculty/{college_id}/
**Summary:** Retrieve a faculty member profile

- **Operation ID:** `api_v1_accounts_faculty_retrieve`
- **Documentation:** [`backend_endpoints.md#L2686-L2718`](./backend_endpoints.md#L2686-L2718)
- **View/Handler/Consumer:** [`FacultyViewSet`](./backend/accounts/views/faculty.py#L8) (Lines 8-34)
- **Serializer(s):** [`FacultySerializer`](./backend/accounts/serializers.py#L88) (Lines 88-108)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `PUT` /api/v1/accounts/faculty/{college_id}/
**Summary:** Fully update a faculty member profile

- **Operation ID:** `api_v1_accounts_faculty_update`
- **Documentation:** [`backend_endpoints.md#L2721-L2793`](./backend_endpoints.md#L2721-L2793)
- **View/Handler/Consumer:** [`FacultyViewSet`](./backend/accounts/views/faculty.py#L8) (Lines 8-34)
- **Serializer(s):** [`FacultySerializer`](./backend/accounts/serializers.py#L88) (Lines 88-108)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `PATCH` /api/v1/accounts/faculty/{college_id}/
**Summary:** Partially update a faculty member profile

- **Operation ID:** `api_v1_accounts_faculty_partial_update`
- **Documentation:** [`backend_endpoints.md#L2796-L2868`](./backend_endpoints.md#L2796-L2868)
- **View/Handler/Consumer:** [`FacultyViewSet`](./backend/accounts/views/faculty.py#L8) (Lines 8-34)
- **Serializer(s):** [`FacultySerializer`](./backend/accounts/serializers.py#L88) (Lines 88-108)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `DELETE` /api/v1/accounts/faculty/{college_id}/
**Summary:** Deactivate a faculty member account

- **Operation ID:** `api_v1_accounts_faculty_destroy`
- **Documentation:** [`backend_endpoints.md#L2871-L2892`](./backend_endpoints.md#L2871-L2892)
- **View/Handler/Consumer:** [`FacultyViewSet`](./backend/accounts/views/faculty.py#L8) (Lines 8-34)
- **Serializer(s):** [`FacultySerializer`](./backend/accounts/serializers.py#L88) (Lines 88-108)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `GET` /api/v1/accounts/me/
**Summary:** Get current user's profile

- **Operation ID:** `api_v1_accounts_me_retrieve`
- **Documentation:** [`backend_endpoints.md#L2897-L2948`](./backend_endpoints.md#L2897-L2948)
- **View/Handler/Consumer:** [`me`](./backend/accounts/views/me.py#L11) (Lines 11-22)
- **Serializer(s):** [`StudentSerializer`](./backend/accounts/serializers.py#L65) (Lines 65-87), [`AdminSerializer`](./backend/accounts/serializers.py#L109) (Lines 109-129), [`FacultySerializer`](./backend/accounts/serializers.py#L88) (Lines 88-108), [`UserSerializer`](./backend/accounts/serializers.py#L34) (Lines 34-64)
- **Primary Model:** *None / Raw data*
- **Permissions:** *Default / Public*

---

#### `GET` /api/v1/accounts/students/
**Summary:** List all active students

- **Operation ID:** `api_v1_accounts_students_list`
- **Documentation:** [`backend_endpoints.md#L2953-L2983`](./backend_endpoints.md#L2953-L2983)
- **View/Handler/Consumer:** [`StudentViewSet`](./backend/accounts/views/student.py#L21) (Lines 21-123)
- **Serializer(s):** [`StudentSerializer`](./backend/accounts/serializers.py#L65) (Lines 65-87)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsStudent`](./backend/common/permissions/IsStudent.py#L3)

---

#### `POST` /api/v1/accounts/students/
**Summary:** Create a new student

- **Operation ID:** `api_v1_accounts_students_create`
- **Documentation:** [`backend_endpoints.md#L2986-L3069`](./backend_endpoints.md#L2986-L3069)
- **View/Handler/Consumer:** [`StudentViewSet`](./backend/accounts/views/student.py#L21) (Lines 21-123)
- **Serializer(s):** [`StudentSerializer`](./backend/accounts/serializers.py#L65) (Lines 65-87)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsStudent`](./backend/common/permissions/IsStudent.py#L3)

---

#### `GET` /api/v1/accounts/students/{college_id}/
**Summary:** Retrieve a student profile

- **Operation ID:** `api_v1_accounts_students_retrieve`
- **Documentation:** [`backend_endpoints.md#L3074-L3111`](./backend_endpoints.md#L3074-L3111)
- **View/Handler/Consumer:** [`StudentViewSet`](./backend/accounts/views/student.py#L21) (Lines 21-123)
- **Serializer(s):** [`StudentSerializer`](./backend/accounts/serializers.py#L65) (Lines 65-87)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsStudent`](./backend/common/permissions/IsStudent.py#L3)

---

#### `PUT` /api/v1/accounts/students/{college_id}/
**Summary:** Fully update a student profile

- **Operation ID:** `api_v1_accounts_students_update`
- **Documentation:** [`backend_endpoints.md#L3114-L3206`](./backend_endpoints.md#L3114-L3206)
- **View/Handler/Consumer:** [`StudentViewSet`](./backend/accounts/views/student.py#L21) (Lines 21-123)
- **Serializer(s):** [`StudentSerializer`](./backend/accounts/serializers.py#L65) (Lines 65-87)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsStudent`](./backend/common/permissions/IsStudent.py#L3)

---

#### `PATCH` /api/v1/accounts/students/{college_id}/
**Summary:** Partially update a student profile

- **Operation ID:** `api_v1_accounts_students_partial_update`
- **Documentation:** [`backend_endpoints.md#L3209-L3301`](./backend_endpoints.md#L3209-L3301)
- **View/Handler/Consumer:** [`StudentViewSet`](./backend/accounts/views/student.py#L21) (Lines 21-123)
- **Serializer(s):** [`StudentSerializer`](./backend/accounts/serializers.py#L65) (Lines 65-87)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsStudent`](./backend/common/permissions/IsStudent.py#L3)

---

#### `DELETE` /api/v1/accounts/students/{college_id}/
**Summary:** Deactivate a student account

- **Operation ID:** `api_v1_accounts_students_destroy`
- **Documentation:** [`backend_endpoints.md#L3304-L3325`](./backend_endpoints.md#L3304-L3325)
- **View/Handler/Consumer:** [`StudentViewSet`](./backend/accounts/views/student.py#L21) (Lines 21-123)
- **Serializer(s):** [`StudentSerializer`](./backend/accounts/serializers.py#L65) (Lines 65-87)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsStudent`](./backend/common/permissions/IsStudent.py#L3)

---

#### `PATCH` /api/v1/accounts/students/{college_id}/assign-curriculum/
**Summary:** Assign curriculum to student

- **Operation ID:** `api_v1_accounts_students_assign_curriculum_partial_update`
- **Documentation:** [`backend_endpoints.md#L3330-L3386`](./backend_endpoints.md#L3330-L3386)
- **View/Handler/Consumer:** [`StudentViewSet`](./backend/accounts/views/student.py#L21) (Lines 21-123)
- **Serializer(s):** [`StudentSerializer`](./backend/accounts/serializers.py#L65) (Lines 65-87)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsStudent`](./backend/common/permissions/IsStudent.py#L3)

---

#### `POST` /api/v1/accounts/students/{college_id}/refresh-gpa/
**Summary:** Refresh student GPA

- **Operation ID:** `api_v1_accounts_students_refresh_gpa_create`
- **Documentation:** [`backend_endpoints.md#L3391-L3419`](./backend_endpoints.md#L3391-L3419)
- **View/Handler/Consumer:** [`StudentViewSet`](./backend/accounts/views/student.py#L21) (Lines 21-123)
- **Serializer(s):** [`StudentSerializer`](./backend/accounts/serializers.py#L65) (Lines 65-87)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsStudent`](./backend/common/permissions/IsStudent.py#L3)

---

#### `GET` /api/v1/accounts/students/me/curriculum/
**Summary:** Get study plan for student

- **Operation ID:** `api_v1_accounts_students_me_curriculum_retrieve`
- **Documentation:** [`backend_endpoints.md#L3424-L3461`](./backend_endpoints.md#L3424-L3461)
- **View/Handler/Consumer:** [`StudentViewSet`](./backend/accounts/views/student.py#L21) (Lines 21-123)
- **Serializer(s):** [`StudentSerializer`](./backend/accounts/serializers.py#L65) (Lines 65-87)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsStudent`](./backend/common/permissions/IsStudent.py#L3)

---

#### `GET` /api/v1/accounts/students/me/eligible-courses/
**Summary:** Get eligible courses for student

- **Operation ID:** `api_v1_accounts_students_me_eligible_courses_retrieve`
- **Documentation:** [`backend_endpoints.md#L3466-L3492`](./backend_endpoints.md#L3466-L3492)
- **View/Handler/Consumer:** [`StudentViewSet`](./backend/accounts/views/student.py#L21) (Lines 21-123)
- **Serializer(s):** [`StudentSerializer`](./backend/accounts/serializers.py#L65) (Lines 65-87)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsStudent`](./backend/common/permissions/IsStudent.py#L3)

---

#### `GET` /api/v1/accounts/students/me/graduation-audit/
**Summary:** Get graduation audit

- **Operation ID:** `api_v1_accounts_students_me_graduation_audit_retrieve`
- **Documentation:** [`backend_endpoints.md#L3497-L3524`](./backend_endpoints.md#L3497-L3524)
- **View/Handler/Consumer:** [`StudentViewSet`](./backend/accounts/views/student.py#L21) (Lines 21-123)
- **Serializer(s):** [`StudentSerializer`](./backend/accounts/serializers.py#L65) (Lines 65-87)
- **Primary Model:** [`User`](./backend/accounts/models.py#L48) (Lines 48-93)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsStudent`](./backend/common/permissions/IsStudent.py#L3)

---

## Assignments Endpoints

| Method | Route | Operation ID | View / Class | Documentation Link |
|---|---|---|---|---|
| **`GET`** | `/api/v1/{course_code}/assignments/` | `api_v1_assignments_list` | [`AssignmentViewSet`](./backend/assignments/views.py#L25) | [`backend_endpoints.md#L44-L81`](./backend_endpoints.md#L44-L81) |
| **`POST`** | `/api/v1/{course_code}/assignments/` | `api_v1_assignments_create` | [`AssignmentViewSet`](./backend/assignments/views.py#L25) | [`backend_endpoints.md#L84-L135`](./backend_endpoints.md#L84-L135) |
| **`GET`** | `/api/v1/{course_code}/assignments/{assignment_pk}/submissions/` | `api_v1_assignments_submissions_list` | [`SubmissionViewSet`](./backend/assignments/views.py#L108) | [`backend_endpoints.md#L140-L178`](./backend_endpoints.md#L140-L178) |
| **`POST`** | `/api/v1/{course_code}/assignments/{assignment_pk}/submissions/` | `api_v1_assignments_submissions_create` | [`SubmissionViewSet`](./backend/assignments/views.py#L108) | [`backend_endpoints.md#L181-L229`](./backend_endpoints.md#L181-L229) |
| **`GET`** | `/api/v1/{course_code}/assignments/{assignment_pk}/submissions/{id}/` | `api_v1_assignments_submissions_retrieve` | [`SubmissionViewSet`](./backend/assignments/views.py#L108) | [`backend_endpoints.md#L234-L273`](./backend_endpoints.md#L234-L273) |
| **`PATCH`** | `/api/v1/{course_code}/assignments/{assignment_pk}/submissions/{id}/` | `api_v1_assignments_submissions_partial_update` | [`SubmissionViewSet`](./backend/assignments/views.py#L108) | [`backend_endpoints.md#L276-L343`](./backend_endpoints.md#L276-L343) |
| **`PATCH`** | `/api/v1/{course_code}/assignments/{assignment_pk}/submissions/{id}/grade/` | `api_v1_assignments_submissions_grade_partial_update` | [`SubmissionViewSet`](./backend/assignments/views.py#L108) | [`backend_endpoints.md#L348-L409`](./backend_endpoints.md#L348-L409) |
| **`GET`** | `/api/v1/{course_code}/assignments/{id}/` | `api_v1_assignments_retrieve` | [`AssignmentViewSet`](./backend/assignments/views.py#L25) | [`backend_endpoints.md#L414-L452`](./backend_endpoints.md#L414-L452) |
| **`PUT`** | `/api/v1/{course_code}/assignments/{id}/` | `api_v1_assignments_update` | [`AssignmentViewSet`](./backend/assignments/views.py#L25) | [`backend_endpoints.md#L455-L509`](./backend_endpoints.md#L455-L509) |
| **`PATCH`** | `/api/v1/{course_code}/assignments/{id}/` | `api_v1_assignments_partial_update` | [`AssignmentViewSet`](./backend/assignments/views.py#L25) | [`backend_endpoints.md#L512-L566`](./backend_endpoints.md#L512-L566) |
| **`DELETE`** | `/api/v1/{course_code}/assignments/{id}/` | `api_v1_assignments_destroy` | [`AssignmentViewSet`](./backend/assignments/views.py#L25) | [`backend_endpoints.md#L569-L591`](./backend_endpoints.md#L569-L591) |

### Details

#### `GET` /api/v1/{course_code}/assignments/
**Summary:** List course assignments

- **Operation ID:** `api_v1_assignments_list`
- **Documentation:** [`backend_endpoints.md#L44-L81`](./backend_endpoints.md#L44-L81)
- **View/Handler/Consumer:** [`AssignmentViewSet`](./backend/assignments/views.py#L25) (Lines 25-106)
- **Serializer(s):** [`AssignmentSerializer`](./backend/assignments/serializers.py#L10) (Lines 10-32), [`AssignmentWriteSerializer`](./backend/assignments/serializers.py#L33) (Lines 33-54)
- **Primary Model:** [`Assignment`](./backend/assignments/models.py#L22) (Lines 22-50)
- **Permissions:** `IsAuthenticated`, [`IsEnrolledStudent`](./backend/assignments/permissions.py#L24), [`IsAssignedFaculty`](./backend/assignments/permissions.py#L5)

---

#### `POST` /api/v1/{course_code}/assignments/
**Summary:** Create an assignment

- **Operation ID:** `api_v1_assignments_create`
- **Documentation:** [`backend_endpoints.md#L84-L135`](./backend_endpoints.md#L84-L135)
- **View/Handler/Consumer:** [`AssignmentViewSet`](./backend/assignments/views.py#L25) (Lines 25-106)
- **Serializer(s):** [`AssignmentSerializer`](./backend/assignments/serializers.py#L10) (Lines 10-32), [`AssignmentWriteSerializer`](./backend/assignments/serializers.py#L33) (Lines 33-54)
- **Primary Model:** [`Assignment`](./backend/assignments/models.py#L22) (Lines 22-50)
- **Permissions:** `IsAuthenticated`, [`IsEnrolledStudent`](./backend/assignments/permissions.py#L24), [`IsAssignedFaculty`](./backend/assignments/permissions.py#L5)

---

#### `GET` /api/v1/{course_code}/assignments/{assignment_pk}/submissions/
**Summary:** List submissions

- **Operation ID:** `api_v1_assignments_submissions_list`
- **Documentation:** [`backend_endpoints.md#L140-L178`](./backend_endpoints.md#L140-L178)
- **View/Handler/Consumer:** [`SubmissionViewSet`](./backend/assignments/views.py#L108) (Lines 108-205)
- **Serializer(s):** [`SubmissionSerializer`](./backend/assignments/serializers.py#L59) (Lines 59-93), [`SubmissionCreateSerializer`](./backend/assignments/serializers.py#L94) (Lines 94-104), [`GradeSubmissionSerializer`](./backend/assignments/serializers.py#L105) (Lines 105-122)
- **Primary Model:** [`CourseFaculty`](./backend/courses/models.py#L56) (Lines 56-79)
- **Permissions:** `IsAuthenticated`, [`IsEnrolledStudent`](./backend/assignments/permissions.py#L24), [`IsAssignedFaculty`](./backend/assignments/permissions.py#L5)

---

#### `POST` /api/v1/{course_code}/assignments/{assignment_pk}/submissions/
**Summary:** Submit an assignment

- **Operation ID:** `api_v1_assignments_submissions_create`
- **Documentation:** [`backend_endpoints.md#L181-L229`](./backend_endpoints.md#L181-L229)
- **View/Handler/Consumer:** [`SubmissionViewSet`](./backend/assignments/views.py#L108) (Lines 108-205)
- **Serializer(s):** [`SubmissionSerializer`](./backend/assignments/serializers.py#L59) (Lines 59-93), [`SubmissionCreateSerializer`](./backend/assignments/serializers.py#L94) (Lines 94-104), [`GradeSubmissionSerializer`](./backend/assignments/serializers.py#L105) (Lines 105-122)
- **Primary Model:** [`CourseFaculty`](./backend/courses/models.py#L56) (Lines 56-79)
- **Permissions:** `IsAuthenticated`, [`IsEnrolledStudent`](./backend/assignments/permissions.py#L24), [`IsAssignedFaculty`](./backend/assignments/permissions.py#L5)

---

#### `GET` /api/v1/{course_code}/assignments/{assignment_pk}/submissions/{id}/
**Summary:** Retrieve a submission

- **Operation ID:** `api_v1_assignments_submissions_retrieve`
- **Documentation:** [`backend_endpoints.md#L234-L273`](./backend_endpoints.md#L234-L273)
- **View/Handler/Consumer:** [`SubmissionViewSet`](./backend/assignments/views.py#L108) (Lines 108-205)
- **Serializer(s):** [`SubmissionSerializer`](./backend/assignments/serializers.py#L59) (Lines 59-93), [`SubmissionCreateSerializer`](./backend/assignments/serializers.py#L94) (Lines 94-104), [`GradeSubmissionSerializer`](./backend/assignments/serializers.py#L105) (Lines 105-122)
- **Primary Model:** [`CourseFaculty`](./backend/courses/models.py#L56) (Lines 56-79)
- **Permissions:** `IsAuthenticated`, [`IsEnrolledStudent`](./backend/assignments/permissions.py#L24), [`IsAssignedFaculty`](./backend/assignments/permissions.py#L5)

---

#### `PATCH` /api/v1/{course_code}/assignments/{assignment_pk}/submissions/{id}/

- **Operation ID:** `api_v1_assignments_submissions_partial_update`
- **Documentation:** [`backend_endpoints.md#L276-L343`](./backend_endpoints.md#L276-L343)
- **View/Handler/Consumer:** [`SubmissionViewSet`](./backend/assignments/views.py#L108) (Lines 108-205)
- **Serializer(s):** [`SubmissionSerializer`](./backend/assignments/serializers.py#L59) (Lines 59-93), [`SubmissionCreateSerializer`](./backend/assignments/serializers.py#L94) (Lines 94-104), [`GradeSubmissionSerializer`](./backend/assignments/serializers.py#L105) (Lines 105-122)
- **Primary Model:** [`CourseFaculty`](./backend/courses/models.py#L56) (Lines 56-79)
- **Permissions:** `IsAuthenticated`, [`IsEnrolledStudent`](./backend/assignments/permissions.py#L24), [`IsAssignedFaculty`](./backend/assignments/permissions.py#L5)

---

#### `PATCH` /api/v1/{course_code}/assignments/{assignment_pk}/submissions/{id}/grade/
**Summary:** Grade a submission

- **Operation ID:** `api_v1_assignments_submissions_grade_partial_update`
- **Documentation:** [`backend_endpoints.md#L348-L409`](./backend_endpoints.md#L348-L409)
- **View/Handler/Consumer:** [`SubmissionViewSet`](./backend/assignments/views.py#L108) (Lines 108-205)
- **Serializer(s):** [`SubmissionSerializer`](./backend/assignments/serializers.py#L59) (Lines 59-93), [`SubmissionCreateSerializer`](./backend/assignments/serializers.py#L94) (Lines 94-104), [`GradeSubmissionSerializer`](./backend/assignments/serializers.py#L105) (Lines 105-122)
- **Primary Model:** [`CourseFaculty`](./backend/courses/models.py#L56) (Lines 56-79)
- **Permissions:** `IsAuthenticated`, [`IsEnrolledStudent`](./backend/assignments/permissions.py#L24), [`IsAssignedFaculty`](./backend/assignments/permissions.py#L5)

---

#### `GET` /api/v1/{course_code}/assignments/{id}/
**Summary:** Retrieve an assignment

- **Operation ID:** `api_v1_assignments_retrieve`
- **Documentation:** [`backend_endpoints.md#L414-L452`](./backend_endpoints.md#L414-L452)
- **View/Handler/Consumer:** [`AssignmentViewSet`](./backend/assignments/views.py#L25) (Lines 25-106)
- **Serializer(s):** [`AssignmentSerializer`](./backend/assignments/serializers.py#L10) (Lines 10-32), [`AssignmentWriteSerializer`](./backend/assignments/serializers.py#L33) (Lines 33-54)
- **Primary Model:** [`Assignment`](./backend/assignments/models.py#L22) (Lines 22-50)
- **Permissions:** `IsAuthenticated`, [`IsEnrolledStudent`](./backend/assignments/permissions.py#L24), [`IsAssignedFaculty`](./backend/assignments/permissions.py#L5)

---

#### `PUT` /api/v1/{course_code}/assignments/{id}/
**Summary:** Update an assignment (full)

- **Operation ID:** `api_v1_assignments_update`
- **Documentation:** [`backend_endpoints.md#L455-L509`](./backend_endpoints.md#L455-L509)
- **View/Handler/Consumer:** [`AssignmentViewSet`](./backend/assignments/views.py#L25) (Lines 25-106)
- **Serializer(s):** [`AssignmentSerializer`](./backend/assignments/serializers.py#L10) (Lines 10-32), [`AssignmentWriteSerializer`](./backend/assignments/serializers.py#L33) (Lines 33-54)
- **Primary Model:** [`Assignment`](./backend/assignments/models.py#L22) (Lines 22-50)
- **Permissions:** `IsAuthenticated`, [`IsEnrolledStudent`](./backend/assignments/permissions.py#L24), [`IsAssignedFaculty`](./backend/assignments/permissions.py#L5)

---

#### `PATCH` /api/v1/{course_code}/assignments/{id}/
**Summary:** Partially update an assignment

- **Operation ID:** `api_v1_assignments_partial_update`
- **Documentation:** [`backend_endpoints.md#L512-L566`](./backend_endpoints.md#L512-L566)
- **View/Handler/Consumer:** [`AssignmentViewSet`](./backend/assignments/views.py#L25) (Lines 25-106)
- **Serializer(s):** [`AssignmentSerializer`](./backend/assignments/serializers.py#L10) (Lines 10-32), [`AssignmentWriteSerializer`](./backend/assignments/serializers.py#L33) (Lines 33-54)
- **Primary Model:** [`Assignment`](./backend/assignments/models.py#L22) (Lines 22-50)
- **Permissions:** `IsAuthenticated`, [`IsEnrolledStudent`](./backend/assignments/permissions.py#L24), [`IsAssignedFaculty`](./backend/assignments/permissions.py#L5)

---

#### `DELETE` /api/v1/{course_code}/assignments/{id}/
**Summary:** Delete an assignment

- **Operation ID:** `api_v1_assignments_destroy`
- **Documentation:** [`backend_endpoints.md#L569-L591`](./backend_endpoints.md#L569-L591)
- **View/Handler/Consumer:** [`AssignmentViewSet`](./backend/assignments/views.py#L25) (Lines 25-106)
- **Serializer(s):** [`AssignmentSerializer`](./backend/assignments/serializers.py#L10) (Lines 10-32), [`AssignmentWriteSerializer`](./backend/assignments/serializers.py#L33) (Lines 33-54)
- **Primary Model:** [`Assignment`](./backend/assignments/models.py#L22) (Lines 22-50)
- **Permissions:** `IsAuthenticated`, [`IsEnrolledStudent`](./backend/assignments/permissions.py#L24), [`IsAssignedFaculty`](./backend/assignments/permissions.py#L5)

---

## Attendances Endpoints

| Method | Route | Operation ID | View / Class | Documentation Link |
|---|---|---|---|---|
| **`POST`** | `/api/v1/{course_code}/attendance/mark_attendance/` | `api_v1_attendance_mark_attendance_create` | [`AttendanceViewSet`](./backend/attendances/view.py#L37) | [`backend_endpoints.md#L596-L671`](./backend_endpoints.md#L596-L671) |
| **`GET`** | `/api/v1/{course_code}/attendance/me/` | `api_v1_attendance_me_retrieve` | [`AttendanceViewSet`](./backend/attendances/view.py#L37) | [`backend_endpoints.md#L676-L710`](./backend_endpoints.md#L676-L710) |
| **`GET`** | `/api/v1/{course_code}/attendance/sessions/` | `api_v1_attendance_sessions_list` | [`AttendanceViewSet`](./backend/attendances/view.py#L37) | [`backend_endpoints.md#L715-L746`](./backend_endpoints.md#L715-L746) |
| **`POST`** | `/api/v1/{course_code}/attendance/sessions/` | `api_v1_attendance_sessions_create` | [`AttendanceViewSet`](./backend/attendances/view.py#L37) | [`backend_endpoints.md#L749-L803`](./backend_endpoints.md#L749-L803) |
| **`GET`** | `/api/v1/{course_code}/attendance/sessions/{session_id}/` | `api_v1_attendance_sessions_retrieve` | [`AttendanceViewSet`](./backend/attendances/view.py#L37) | [`backend_endpoints.md#L808-L853`](./backend_endpoints.md#L808-L853) |
| **`PATCH`** | `/api/v1/{course_code}/attendance/sessions/{session_id}/extend/` | `api_v1_attendance_sessions_extend_partial_update` | [`AttendanceViewSet`](./backend/attendances/view.py#L37) | [`backend_endpoints.md#L858-L899`](./backend_endpoints.md#L858-L899) |
| **`GET`** | `/api/v1/{course_code}/attendance/summary/` | `api_v1_attendance_summary_retrieve` | [`AttendanceViewSet`](./backend/attendances/view.py#L37) | [`backend_endpoints.md#L904-L945`](./backend_endpoints.md#L904-L945) |

### Details

#### `POST` /api/v1/{course_code}/attendance/mark_attendance/
**Summary:** Mark attendance

- **Operation ID:** `api_v1_attendance_mark_attendance_create`
- **Documentation:** [`backend_endpoints.md#L596-L671`](./backend_endpoints.md#L596-L671)
- **View/Handler/Consumer:** [`AttendanceViewSet`](./backend/attendances/view.py#L37) (Lines 37-334)
- **Serializer(s):** [`CourseAttendanceSummarySerializer`](./backend/attendances/serializers.py#L107) (Lines 107-109), [`AttendanceSessionSerializer`](./backend/attendances/serializers.py#L29) (Lines 29-49), [`FacultySessionDetailSerializer`](./backend/attendances/serializers.py#L66) (Lines 66-90), [`StudentAttendanceStatsSerializer`](./backend/attendances/serializers.py#L91) (Lines 91-97), [`MessageSerializer`](./backend/attendances/docs.py#L10) (Lines 10-12)
- **Primary Model:** [`AttendanceSession`](./backend/attendances/models.py#L8) (Lines 8-51)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `GET` /api/v1/{course_code}/attendance/me/
**Summary:** Get my attendance summary

- **Operation ID:** `api_v1_attendance_me_retrieve`
- **Documentation:** [`backend_endpoints.md#L676-L710`](./backend_endpoints.md#L676-L710)
- **View/Handler/Consumer:** [`AttendanceViewSet`](./backend/attendances/view.py#L37) (Lines 37-334)
- **Serializer(s):** [`CourseAttendanceSummarySerializer`](./backend/attendances/serializers.py#L107) (Lines 107-109), [`AttendanceSessionSerializer`](./backend/attendances/serializers.py#L29) (Lines 29-49), [`FacultySessionDetailSerializer`](./backend/attendances/serializers.py#L66) (Lines 66-90), [`StudentAttendanceStatsSerializer`](./backend/attendances/serializers.py#L91) (Lines 91-97), [`MessageSerializer`](./backend/attendances/docs.py#L10) (Lines 10-12)
- **Primary Model:** [`AttendanceSession`](./backend/attendances/models.py#L8) (Lines 8-51)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `GET` /api/v1/{course_code}/attendance/sessions/
**Summary:** List attendance sessions

- **Operation ID:** `api_v1_attendance_sessions_list`
- **Documentation:** [`backend_endpoints.md#L715-L746`](./backend_endpoints.md#L715-L746)
- **View/Handler/Consumer:** [`AttendanceViewSet`](./backend/attendances/view.py#L37) (Lines 37-334)
- **Serializer(s):** [`CourseAttendanceSummarySerializer`](./backend/attendances/serializers.py#L107) (Lines 107-109), [`AttendanceSessionSerializer`](./backend/attendances/serializers.py#L29) (Lines 29-49), [`FacultySessionDetailSerializer`](./backend/attendances/serializers.py#L66) (Lines 66-90), [`StudentAttendanceStatsSerializer`](./backend/attendances/serializers.py#L91) (Lines 91-97), [`MessageSerializer`](./backend/attendances/docs.py#L10) (Lines 10-12)
- **Primary Model:** [`AttendanceSession`](./backend/attendances/models.py#L8) (Lines 8-51)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `POST` /api/v1/{course_code}/attendance/sessions/
**Summary:** Create attendance session

- **Operation ID:** `api_v1_attendance_sessions_create`
- **Documentation:** [`backend_endpoints.md#L749-L803`](./backend_endpoints.md#L749-L803)
- **View/Handler/Consumer:** [`AttendanceViewSet`](./backend/attendances/view.py#L37) (Lines 37-334)
- **Serializer(s):** [`CourseAttendanceSummarySerializer`](./backend/attendances/serializers.py#L107) (Lines 107-109), [`AttendanceSessionSerializer`](./backend/attendances/serializers.py#L29) (Lines 29-49), [`FacultySessionDetailSerializer`](./backend/attendances/serializers.py#L66) (Lines 66-90), [`StudentAttendanceStatsSerializer`](./backend/attendances/serializers.py#L91) (Lines 91-97), [`MessageSerializer`](./backend/attendances/docs.py#L10) (Lines 10-12)
- **Primary Model:** [`AttendanceSession`](./backend/attendances/models.py#L8) (Lines 8-51)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `GET` /api/v1/{course_code}/attendance/sessions/{session_id}/
**Summary:** Get attendance session details

- **Operation ID:** `api_v1_attendance_sessions_retrieve`
- **Documentation:** [`backend_endpoints.md#L808-L853`](./backend_endpoints.md#L808-L853)
- **View/Handler/Consumer:** [`AttendanceViewSet`](./backend/attendances/view.py#L37) (Lines 37-334)
- **Serializer(s):** [`CourseAttendanceSummarySerializer`](./backend/attendances/serializers.py#L107) (Lines 107-109), [`AttendanceSessionSerializer`](./backend/attendances/serializers.py#L29) (Lines 29-49), [`FacultySessionDetailSerializer`](./backend/attendances/serializers.py#L66) (Lines 66-90), [`StudentAttendanceStatsSerializer`](./backend/attendances/serializers.py#L91) (Lines 91-97), [`MessageSerializer`](./backend/attendances/docs.py#L10) (Lines 10-12)
- **Primary Model:** [`AttendanceSession`](./backend/attendances/models.py#L8) (Lines 8-51)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `PATCH` /api/v1/{course_code}/attendance/sessions/{session_id}/extend/
**Summary:** Extend attendance session

- **Operation ID:** `api_v1_attendance_sessions_extend_partial_update`
- **Documentation:** [`backend_endpoints.md#L858-L899`](./backend_endpoints.md#L858-L899)
- **View/Handler/Consumer:** [`AttendanceViewSet`](./backend/attendances/view.py#L37) (Lines 37-334)
- **Serializer(s):** [`CourseAttendanceSummarySerializer`](./backend/attendances/serializers.py#L107) (Lines 107-109), [`AttendanceSessionSerializer`](./backend/attendances/serializers.py#L29) (Lines 29-49), [`FacultySessionDetailSerializer`](./backend/attendances/serializers.py#L66) (Lines 66-90), [`StudentAttendanceStatsSerializer`](./backend/attendances/serializers.py#L91) (Lines 91-97), [`MessageSerializer`](./backend/attendances/docs.py#L10) (Lines 10-12)
- **Primary Model:** [`AttendanceSession`](./backend/attendances/models.py#L8) (Lines 8-51)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `GET` /api/v1/{course_code}/attendance/summary/
**Summary:** Get course attendance summary

- **Operation ID:** `api_v1_attendance_summary_retrieve`
- **Documentation:** [`backend_endpoints.md#L904-L945`](./backend_endpoints.md#L904-L945)
- **View/Handler/Consumer:** [`AttendanceViewSet`](./backend/attendances/view.py#L37) (Lines 37-334)
- **Serializer(s):** [`CourseAttendanceSummarySerializer`](./backend/attendances/serializers.py#L107) (Lines 107-109), [`AttendanceSessionSerializer`](./backend/attendances/serializers.py#L29) (Lines 29-49), [`FacultySessionDetailSerializer`](./backend/attendances/serializers.py#L66) (Lines 66-90), [`StudentAttendanceStatsSerializer`](./backend/attendances/serializers.py#L91) (Lines 91-97), [`MessageSerializer`](./backend/attendances/docs.py#L10) (Lines 10-12)
- **Primary Model:** [`AttendanceSession`](./backend/attendances/models.py#L8) (Lines 8-51)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

## Communication Endpoints

| Method | Route | Operation ID | View / Class | Documentation Link |
|---|---|---|---|---|
| **`GET`** | `/api/v1/chat/` | `api_v1_chat_list` | [`ChatGroupListView`](./backend/communication/views.py#L12) | [`backend_endpoints.md#L3529-L3550`](./backend_endpoints.md#L3529-L3550) |
| **`GET`** | `/api/v1/chat/{course_code}/messages/` | `api_v1_chat_messages_list` | [`ChatMessageListView`](./backend/communication/views.py#L34) | [`backend_endpoints.md#L3555-L3597`](./backend_endpoints.md#L3555-L3597) |
| **`POST`** | `/api/v1/chatbot/advisor/` | `api_v1_chatbot_advisor_create` | [`ChatGroupListView`](./backend/communication/views.py#L12) | [`backend_endpoints.md#L3602-L3670`](./backend_endpoints.md#L3602-L3670) |
| **`POST`** | `/api/v1/chatbot/chat/` | `api_v1_chatbot_chat_create` | [`ChatGroupListView`](./backend/communication/views.py#L12) | [`backend_endpoints.md#L3675-L3734`](./backend_endpoints.md#L3675-L3734) |
| **`GET`** | `/ws/chat/{course_code}/` | `chat_websocket_connect` | [`ChatConsumer`](./backend/communication/consumers.py#L38) | [`backend_endpoints.md#L6270-L6292`](./backend_endpoints.md#L6270-L6292) |

### Details

#### `GET` /api/v1/chat/
**Summary:** List my course chat groups

- **Operation ID:** `api_v1_chat_list`
- **Documentation:** [`backend_endpoints.md#L3529-L3550`](./backend_endpoints.md#L3529-L3550)
- **View/Handler/Consumer:** [`ChatGroupListView`](./backend/communication/views.py#L12) (Lines 12-28)
- **Serializer(s):** [`ChatGroupSerializer`](./backend/communication/serializers.py#L16) (Lines 16-26)
- **Primary Model:** [`ChatGroup`](./backend/communication/models.py#L6) (Lines 6-23)
- **Permissions:** `IsAuthenticated`

---

#### `GET` /api/v1/chat/{course_code}/messages/
**Summary:** List messages for a course chat group

- **Operation ID:** `api_v1_chat_messages_list`
- **Documentation:** [`backend_endpoints.md#L3555-L3597`](./backend_endpoints.md#L3555-L3597)
- **View/Handler/Consumer:** [`ChatMessageListView`](./backend/communication/views.py#L34) (Lines 34-57)
- **Serializer(s):** [`ChatMessageSerializer`](./backend/communication/serializers.py#L27) (Lines 27-35)
- **Primary Model:** [`ChatMessage`](./backend/communication/models.py#L51) (Lines 51-81)
- **Permissions:** `IsAuthenticated`

---

#### `POST` /api/v1/chatbot/advisor/
**Summary:** Consult with the AI Academic Advisor

- **Operation ID:** `api_v1_chatbot_advisor_create`
- **Documentation:** [`backend_endpoints.md#L3602-L3670`](./backend_endpoints.md#L3602-L3670)
- **View/Handler/Consumer:** [`ChatGroupListView`](./backend/communication/views.py#L12) (Lines 12-28)
- **Serializer(s):** [`ChatGroupSerializer`](./backend/communication/serializers.py#L16) (Lines 16-26)
- **Primary Model:** [`ChatGroup`](./backend/communication/models.py#L6) (Lines 6-23)
- **Permissions:** `IsAuthenticated`

---

#### `POST` /api/v1/chatbot/chat/
**Summary:** Interact with AI General Chatbot

- **Operation ID:** `api_v1_chatbot_chat_create`
- **Documentation:** [`backend_endpoints.md#L3675-L3734`](./backend_endpoints.md#L3675-L3734)
- **View/Handler/Consumer:** [`ChatGroupListView`](./backend/communication/views.py#L12) (Lines 12-28)
- **Serializer(s):** [`ChatGroupSerializer`](./backend/communication/serializers.py#L16) (Lines 16-26)
- **Primary Model:** [`ChatGroup`](./backend/communication/models.py#L6) (Lines 6-23)
- **Permissions:** `IsAuthenticated`

---

#### `GET` /ws/chat/{course_code}/
**Summary:** Connect to Real-Time Course Chat WebSocket

- **Operation ID:** `chat_websocket_connect`
- **Documentation:** [`backend_endpoints.md#L6270-L6292`](./backend_endpoints.md#L6270-L6292)
- **View/Handler/Consumer:** [`ChatConsumer`](./backend/communication/consumers.py#L38) (Lines 38-142)
- **Serializer(s):** [`ChatMessageSerializer`](./backend/communication/serializers.py#L27) (Lines 27-35)
- **Primary Model:** [`ChatGroup`](./backend/communication/models.py#L6) (Lines 6-23)
- **Permissions:** *Default / Public*

---

## Contents Endpoints

| Method | Route | Operation ID | View / Class | Documentation Link |
|---|---|---|---|---|
| **`GET`** | `/api/v1/{course_code}/contents/` | `api_v1_contents_list` | [`MaterialViewSet`](./backend/contents/views.py#L13) | [`backend_endpoints.md#L950-L985`](./backend_endpoints.md#L950-L985) |
| **`POST`** | `/api/v1/{course_code}/contents/` | `api_v1_contents_create` | [`MaterialViewSet`](./backend/contents/views.py#L13) | [`backend_endpoints.md#L988-L1034`](./backend_endpoints.md#L988-L1034) |
| **`GET`** | `/api/v1/{course_code}/contents/{id}/` | `api_v1_contents_retrieve` | [`MaterialViewSet`](./backend/contents/views.py#L13) | [`backend_endpoints.md#L1039-L1075`](./backend_endpoints.md#L1039-L1075) |
| **`PUT`** | `/api/v1/{course_code}/contents/{id}/` | `api_v1_contents_update` | [`MaterialViewSet`](./backend/contents/views.py#L13) | [`backend_endpoints.md#L1078-L1127`](./backend_endpoints.md#L1078-L1127) |
| **`PATCH`** | `/api/v1/{course_code}/contents/{id}/` | `api_v1_contents_partial_update` | [`MaterialViewSet`](./backend/contents/views.py#L13) | [`backend_endpoints.md#L1130-L1179`](./backend_endpoints.md#L1130-L1179) |
| **`DELETE`** | `/api/v1/{course_code}/contents/{id}/` | `api_v1_contents_destroy` | [`MaterialViewSet`](./backend/contents/views.py#L13) | [`backend_endpoints.md#L1182-L1206`](./backend_endpoints.md#L1182-L1206) |

### Details

#### `GET` /api/v1/{course_code}/contents/
**Summary:** List course materials

- **Operation ID:** `api_v1_contents_list`
- **Documentation:** [`backend_endpoints.md#L950-L985`](./backend_endpoints.md#L950-L985)
- **View/Handler/Consumer:** [`MaterialViewSet`](./backend/contents/views.py#L13) (Lines 13-62)
- **Serializer(s):** [`MaterialSerializer`](./backend/contents/serializers.py#L11) (Lines 11-89)
- **Primary Model:** [`Material`](./backend/contents/models.py#L12) (Lines 12-68)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsFacultyOrAdminOrEnroll`](./backend/contents/permissions.py#L20)

---

#### `POST` /api/v1/{course_code}/contents/
**Summary:** Upload a PDF material

- **Operation ID:** `api_v1_contents_create`
- **Documentation:** [`backend_endpoints.md#L988-L1034`](./backend_endpoints.md#L988-L1034)
- **View/Handler/Consumer:** [`MaterialViewSet`](./backend/contents/views.py#L13) (Lines 13-62)
- **Serializer(s):** [`MaterialSerializer`](./backend/contents/serializers.py#L11) (Lines 11-89)
- **Primary Model:** [`Material`](./backend/contents/models.py#L12) (Lines 12-68)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsFacultyOrAdminOrEnroll`](./backend/contents/permissions.py#L20)

---

#### `GET` /api/v1/{course_code}/contents/{id}/
**Summary:** Retrieve a single material

- **Operation ID:** `api_v1_contents_retrieve`
- **Documentation:** [`backend_endpoints.md#L1039-L1075`](./backend_endpoints.md#L1039-L1075)
- **View/Handler/Consumer:** [`MaterialViewSet`](./backend/contents/views.py#L13) (Lines 13-62)
- **Serializer(s):** [`MaterialSerializer`](./backend/contents/serializers.py#L11) (Lines 11-89)
- **Primary Model:** [`Material`](./backend/contents/models.py#L12) (Lines 12-68)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsFacultyOrAdminOrEnroll`](./backend/contents/permissions.py#L20)

---

#### `PUT` /api/v1/{course_code}/contents/{id}/
**Summary:** Replace a material (full update)

- **Operation ID:** `api_v1_contents_update`
- **Documentation:** [`backend_endpoints.md#L1078-L1127`](./backend_endpoints.md#L1078-L1127)
- **View/Handler/Consumer:** [`MaterialViewSet`](./backend/contents/views.py#L13) (Lines 13-62)
- **Serializer(s):** [`MaterialSerializer`](./backend/contents/serializers.py#L11) (Lines 11-89)
- **Primary Model:** [`Material`](./backend/contents/models.py#L12) (Lines 12-68)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsFacultyOrAdminOrEnroll`](./backend/contents/permissions.py#L20)

---

#### `PATCH` /api/v1/{course_code}/contents/{id}/
**Summary:** Partially update a material

- **Operation ID:** `api_v1_contents_partial_update`
- **Documentation:** [`backend_endpoints.md#L1130-L1179`](./backend_endpoints.md#L1130-L1179)
- **View/Handler/Consumer:** [`MaterialViewSet`](./backend/contents/views.py#L13) (Lines 13-62)
- **Serializer(s):** [`MaterialSerializer`](./backend/contents/serializers.py#L11) (Lines 11-89)
- **Primary Model:** [`Material`](./backend/contents/models.py#L12) (Lines 12-68)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsFacultyOrAdminOrEnroll`](./backend/contents/permissions.py#L20)

---

#### `DELETE` /api/v1/{course_code}/contents/{id}/
**Summary:** Delete a material

- **Operation ID:** `api_v1_contents_destroy`
- **Documentation:** [`backend_endpoints.md#L1182-L1206`](./backend_endpoints.md#L1182-L1206)
- **View/Handler/Consumer:** [`MaterialViewSet`](./backend/contents/views.py#L13) (Lines 13-62)
- **Serializer(s):** [`MaterialSerializer`](./backend/contents/serializers.py#L11) (Lines 11-89)
- **Primary Model:** [`Material`](./backend/contents/models.py#L12) (Lines 12-68)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsFacultyOrAdminOrEnroll`](./backend/contents/permissions.py#L20)

---

## Courses Endpoints

| Method | Route | Operation ID | View / Class | Documentation Link |
|---|---|---|---|---|
| **`GET`** | `/api/v1/courses/` | `api_v1_courses_list` | [`CourseViewSet`](./backend/courses/views/course.py#L21) | [`backend_endpoints.md#L3739-L3768`](./backend_endpoints.md#L3739-L3768) |
| **`POST`** | `/api/v1/courses/` | `api_v1_courses_create` | [`CourseViewSet`](./backend/courses/views/course.py#L21) | [`backend_endpoints.md#L3771-L3858`](./backend_endpoints.md#L3771-L3858) |
| **`GET`** | `/api/v1/courses/{course_code}/` | `api_v1_courses_retrieve` | [`CourseViewSet`](./backend/courses/views/course.py#L21) | [`backend_endpoints.md#L3863-L3899`](./backend_endpoints.md#L3863-L3899) |
| **`PUT`** | `/api/v1/courses/{course_code}/` | `api_v1_courses_update` | [`CourseViewSet`](./backend/courses/views/course.py#L21) | [`backend_endpoints.md#L3902-L3998`](./backend_endpoints.md#L3902-L3998) |
| **`PATCH`** | `/api/v1/courses/{course_code}/` | `api_v1_courses_partial_update` | [`CourseViewSet`](./backend/courses/views/course.py#L21) | [`backend_endpoints.md#L4001-L4097`](./backend_endpoints.md#L4001-L4097) |
| **`DELETE`** | `/api/v1/courses/{course_code}/` | `api_v1_courses_destroy` | [`CourseViewSet`](./backend/courses/views/course.py#L21) | [`backend_endpoints.md#L4100-L4121`](./backend_endpoints.md#L4100-L4121) |
| **`POST`** | `/api/v1/courses/{course_code}/add-prerequisite/` | `api_v1_courses_add_prerequisite_create` | [`CourseViewSet`](./backend/courses/views/course.py#L21) | [`backend_endpoints.md#L4126-L4192`](./backend_endpoints.md#L4126-L4192) |
| **`GET`** | `/api/v1/courses/{course_code}/prerequisites/` | `api_v1_courses_prerequisites_retrieve` | [`CourseViewSet`](./backend/courses/views/course.py#L21) | [`backend_endpoints.md#L4197-L4225`](./backend_endpoints.md#L4197-L4225) |
| **`DELETE`** | `/api/v1/courses/{course_code}/remove-prerequisite/` | `api_v1_courses_remove_prerequisite_destroy` | [`CourseViewSet`](./backend/courses/views/course.py#L21) | [`backend_endpoints.md#L4230-L4270`](./backend_endpoints.md#L4230-L4270) |
| **`GET`** | `/api/v1/courses/{course_course_code}/faculty/` | `api_v1_courses_faculty_list` | [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) | [`backend_endpoints.md#L4275-L4309`](./backend_endpoints.md#L4275-L4309) |
| **`POST`** | `/api/v1/courses/{course_course_code}/faculty/` | `api_v1_courses_faculty_create` | [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) | [`backend_endpoints.md#L4312-L4392`](./backend_endpoints.md#L4312-L4392) |
| **`GET`** | `/api/v1/courses/{course_course_code}/faculty/{id}/` | `api_v1_courses_faculty_retrieve` | [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) | [`backend_endpoints.md#L4397-L4432`](./backend_endpoints.md#L4397-L4432) |
| **`PUT`** | `/api/v1/courses/{course_course_code}/faculty/{id}/` | `api_v1_courses_faculty_update` | [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) | [`backend_endpoints.md#L4435-L4516`](./backend_endpoints.md#L4435-L4516) |
| **`PATCH`** | `/api/v1/courses/{course_course_code}/faculty/{id}/` | `api_v1_courses_faculty_partial_update` | [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) | [`backend_endpoints.md#L4519-L4600`](./backend_endpoints.md#L4519-L4600) |
| **`DELETE`** | `/api/v1/courses/{course_course_code}/faculty/{id}/` | `api_v1_courses_faculty_destroy` | [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) | [`backend_endpoints.md#L4603-L4625`](./backend_endpoints.md#L4603-L4625) |
| **`PATCH`** | `/api/v1/courses/{course_course_code}/faculty/{id}/deactivate/` | `api_v1_courses_faculty_deactivate_partial_update` | [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) | [`backend_endpoints.md#L4630-L4709`](./backend_endpoints.md#L4630-L4709) |
| **`GET`** | `/api/v1/courses/curriculum/` | `api_v1_courses_curriculum_list` | [`CurriculumViewSet`](./backend/courses/views/curriculum.py#L16) | [`backend_endpoints.md#L4714-L4742`](./backend_endpoints.md#L4714-L4742) |
| **`POST`** | `/api/v1/courses/curriculum/` | `api_v1_courses_curriculum_create` | [`CurriculumViewSet`](./backend/courses/views/curriculum.py#L16) | [`backend_endpoints.md#L4745-L4820`](./backend_endpoints.md#L4745-L4820) |
| **`GET`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/` | `api_v1_courses_curriculum_levels_list` | [`CurriculumLevelViewSet`](./backend/courses/views/curriculum.py#L23) | [`backend_endpoints.md#L4825-L4856`](./backend_endpoints.md#L4825-L4856) |
| **`POST`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/` | `api_v1_courses_curriculum_levels_create` | [`CurriculumLevelViewSet`](./backend/courses/views/curriculum.py#L23) | [`backend_endpoints.md#L4859-L4925`](./backend_endpoints.md#L4859-L4925) |
| **`GET`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/` | `api_v1_courses_curriculum_levels_slots_list` | [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) | [`backend_endpoints.md#L4930-L4968`](./backend_endpoints.md#L4930-L4968) |
| **`POST`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/` | `api_v1_courses_curriculum_levels_slots_create` | [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) | [`backend_endpoints.md#L4971-L5062`](./backend_endpoints.md#L4971-L5062) |
| **`GET`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/` | `api_v1_courses_curriculum_levels_slots_retrieve` | [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) | [`backend_endpoints.md#L5067-L5106`](./backend_endpoints.md#L5067-L5106) |
| **`PUT`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/` | `api_v1_courses_curriculum_levels_slots_update` | [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) | [`backend_endpoints.md#L5109-L5203`](./backend_endpoints.md#L5109-L5203) |
| **`PATCH`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/` | `api_v1_courses_curriculum_levels_slots_partial_update` | [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) | [`backend_endpoints.md#L5206-L5300`](./backend_endpoints.md#L5206-L5300) |
| **`DELETE`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/` | `api_v1_courses_curriculum_levels_slots_destroy` | [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) | [`backend_endpoints.md#L5303-L5326`](./backend_endpoints.md#L5303-L5326) |
| **`POST`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/eligible-courses/` | `api_v1_courses_curriculum_levels_slots_eligible_courses_create` | [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) | [`backend_endpoints.md#L5331-L5398`](./backend_endpoints.md#L5331-L5398) |
| **`DELETE`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/eligible-courses/{course_code}/` | `api_v1_courses_curriculum_levels_slots_eligible_courses_destroy` | [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) | [`backend_endpoints.md#L5403-L5427`](./backend_endpoints.md#L5403-L5427) |
| **`GET`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/{id}/` | `api_v1_courses_curriculum_levels_retrieve` | [`CurriculumLevelViewSet`](./backend/courses/views/curriculum.py#L23) | [`backend_endpoints.md#L5432-L5464`](./backend_endpoints.md#L5432-L5464) |
| **`PUT`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/{id}/` | `api_v1_courses_curriculum_levels_update` | [`CurriculumLevelViewSet`](./backend/courses/views/curriculum.py#L23) | [`backend_endpoints.md#L5467-L5536`](./backend_endpoints.md#L5467-L5536) |
| **`PATCH`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/{id}/` | `api_v1_courses_curriculum_levels_partial_update` | [`CurriculumLevelViewSet`](./backend/courses/views/curriculum.py#L23) | [`backend_endpoints.md#L5539-L5608`](./backend_endpoints.md#L5539-L5608) |
| **`DELETE`** | `/api/v1/courses/curriculum/{curriculum_pk}/levels/{id}/` | `api_v1_courses_curriculum_levels_destroy` | [`CurriculumLevelViewSet`](./backend/courses/views/curriculum.py#L23) | [`backend_endpoints.md#L5611-L5633`](./backend_endpoints.md#L5611-L5633) |
| **`GET`** | `/api/v1/courses/curriculum/{id}/` | `api_v1_courses_curriculum_retrieve` | [`CurriculumViewSet`](./backend/courses/views/curriculum.py#L16) | [`backend_endpoints.md#L5638-L5673`](./backend_endpoints.md#L5638-L5673) |
| **`PUT`** | `/api/v1/courses/curriculum/{id}/` | `api_v1_courses_curriculum_update` | [`CurriculumViewSet`](./backend/courses/views/curriculum.py#L16) | [`backend_endpoints.md#L5676-L5760`](./backend_endpoints.md#L5676-L5760) |
| **`PATCH`** | `/api/v1/courses/curriculum/{id}/` | `api_v1_courses_curriculum_partial_update` | [`CurriculumViewSet`](./backend/courses/views/curriculum.py#L16) | [`backend_endpoints.md#L5763-L5847`](./backend_endpoints.md#L5763-L5847) |
| **`DELETE`** | `/api/v1/courses/curriculum/{id}/` | `api_v1_courses_curriculum_destroy` | [`CurriculumViewSet`](./backend/courses/views/curriculum.py#L16) | [`backend_endpoints.md#L5850-L5871`](./backend_endpoints.md#L5850-L5871) |
| **`GET`** | `/api/v1/courses/eligible-courses/` | `api_v1_courses_eligible_courses_retrieve` | [`CourseViewSet`](./backend/courses/views/course.py#L21) | [`backend_endpoints.md#L5876-L5902`](./backend_endpoints.md#L5876-L5902) |
| **`GET`** | `/api/v1/courses/enrollments/` | `api_v1_courses_enrollments_list` | [`EnrollmentViewSet`](./backend/courses/views/enrollment.py#L11) | [`backend_endpoints.md#L5907-L5936`](./backend_endpoints.md#L5907-L5936) |
| **`POST`** | `/api/v1/courses/enrollments/` | `api_v1_courses_enrollments_create` | [`EnrollmentViewSet`](./backend/courses/views/enrollment.py#L11) | [`backend_endpoints.md#L5939-L6018`](./backend_endpoints.md#L5939-L6018) |
| **`GET`** | `/api/v1/courses/enrollments/{id}/` | `api_v1_courses_enrollments_retrieve` | [`EnrollmentViewSet`](./backend/courses/views/enrollment.py#L11) | [`backend_endpoints.md#L6023-L6059`](./backend_endpoints.md#L6023-L6059) |
| **`PUT`** | `/api/v1/courses/enrollments/{id}/` | `api_v1_courses_enrollments_update` | [`EnrollmentViewSet`](./backend/courses/views/enrollment.py#L11) | [`backend_endpoints.md#L6062-L6150`](./backend_endpoints.md#L6062-L6150) |
| **`PATCH`** | `/api/v1/courses/enrollments/{id}/` | `api_v1_courses_enrollments_partial_update` | [`EnrollmentViewSet`](./backend/courses/views/enrollment.py#L11) | [`backend_endpoints.md#L6153-L6241`](./backend_endpoints.md#L6153-L6241) |
| **`DELETE`** | `/api/v1/courses/enrollments/{id}/` | `api_v1_courses_enrollments_destroy` | [`EnrollmentViewSet`](./backend/courses/views/enrollment.py#L11) | [`backend_endpoints.md#L6244-L6265`](./backend_endpoints.md#L6244-L6265) |

### Details

#### `GET` /api/v1/courses/
**Summary:** List all courses

- **Operation ID:** `api_v1_courses_list`
- **Documentation:** [`backend_endpoints.md#L3739-L3768`](./backend_endpoints.md#L3739-L3768)
- **View/Handler/Consumer:** [`CourseViewSet`](./backend/courses/views/course.py#L21) (Lines 21-163)
- **Serializer(s):** [`CourseSerializer`](./backend/courses/serializers.py#L33) (Lines 33-64)
- **Primary Model:** [`Course`](./backend/courses/models.py#L7) (Lines 7-55)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), `IsAuthenticated`, [`IsStudent`](./backend/common/permissions/IsStudent.py#L3), [`CourseAccessPermission`](./backend/courses/permissions.py#L4)

---

#### `POST` /api/v1/courses/
**Summary:** Create a course

- **Operation ID:** `api_v1_courses_create`
- **Documentation:** [`backend_endpoints.md#L3771-L3858`](./backend_endpoints.md#L3771-L3858)
- **View/Handler/Consumer:** [`CourseViewSet`](./backend/courses/views/course.py#L21) (Lines 21-163)
- **Serializer(s):** [`CourseSerializer`](./backend/courses/serializers.py#L33) (Lines 33-64)
- **Primary Model:** [`Course`](./backend/courses/models.py#L7) (Lines 7-55)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), `IsAuthenticated`, [`IsStudent`](./backend/common/permissions/IsStudent.py#L3), [`CourseAccessPermission`](./backend/courses/permissions.py#L4)

---

#### `GET` /api/v1/courses/{course_code}/
**Summary:** Retrieve a course

- **Operation ID:** `api_v1_courses_retrieve`
- **Documentation:** [`backend_endpoints.md#L3863-L3899`](./backend_endpoints.md#L3863-L3899)
- **View/Handler/Consumer:** [`CourseViewSet`](./backend/courses/views/course.py#L21) (Lines 21-163)
- **Serializer(s):** [`CourseSerializer`](./backend/courses/serializers.py#L33) (Lines 33-64)
- **Primary Model:** [`Course`](./backend/courses/models.py#L7) (Lines 7-55)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), `IsAuthenticated`, [`IsStudent`](./backend/common/permissions/IsStudent.py#L3), [`CourseAccessPermission`](./backend/courses/permissions.py#L4)

---

#### `PUT` /api/v1/courses/{course_code}/
**Summary:** Fully update a course

- **Operation ID:** `api_v1_courses_update`
- **Documentation:** [`backend_endpoints.md#L3902-L3998`](./backend_endpoints.md#L3902-L3998)
- **View/Handler/Consumer:** [`CourseViewSet`](./backend/courses/views/course.py#L21) (Lines 21-163)
- **Serializer(s):** [`CourseSerializer`](./backend/courses/serializers.py#L33) (Lines 33-64)
- **Primary Model:** [`Course`](./backend/courses/models.py#L7) (Lines 7-55)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), `IsAuthenticated`, [`IsStudent`](./backend/common/permissions/IsStudent.py#L3), [`CourseAccessPermission`](./backend/courses/permissions.py#L4)

---

#### `PATCH` /api/v1/courses/{course_code}/
**Summary:** Partially update a course

- **Operation ID:** `api_v1_courses_partial_update`
- **Documentation:** [`backend_endpoints.md#L4001-L4097`](./backend_endpoints.md#L4001-L4097)
- **View/Handler/Consumer:** [`CourseViewSet`](./backend/courses/views/course.py#L21) (Lines 21-163)
- **Serializer(s):** [`CourseSerializer`](./backend/courses/serializers.py#L33) (Lines 33-64)
- **Primary Model:** [`Course`](./backend/courses/models.py#L7) (Lines 7-55)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), `IsAuthenticated`, [`IsStudent`](./backend/common/permissions/IsStudent.py#L3), [`CourseAccessPermission`](./backend/courses/permissions.py#L4)

---

#### `DELETE` /api/v1/courses/{course_code}/
**Summary:** Delete a course

- **Operation ID:** `api_v1_courses_destroy`
- **Documentation:** [`backend_endpoints.md#L4100-L4121`](./backend_endpoints.md#L4100-L4121)
- **View/Handler/Consumer:** [`CourseViewSet`](./backend/courses/views/course.py#L21) (Lines 21-163)
- **Serializer(s):** [`CourseSerializer`](./backend/courses/serializers.py#L33) (Lines 33-64)
- **Primary Model:** [`Course`](./backend/courses/models.py#L7) (Lines 7-55)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), `IsAuthenticated`, [`IsStudent`](./backend/common/permissions/IsStudent.py#L3), [`CourseAccessPermission`](./backend/courses/permissions.py#L4)

---

#### `POST` /api/v1/courses/{course_code}/add-prerequisite/
**Summary:** Add a prerequisite to a course

- **Operation ID:** `api_v1_courses_add_prerequisite_create`
- **Documentation:** [`backend_endpoints.md#L4126-L4192`](./backend_endpoints.md#L4126-L4192)
- **View/Handler/Consumer:** [`CourseViewSet`](./backend/courses/views/course.py#L21) (Lines 21-163)
- **Serializer(s):** [`CourseSerializer`](./backend/courses/serializers.py#L33) (Lines 33-64)
- **Primary Model:** [`Course`](./backend/courses/models.py#L7) (Lines 7-55)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), `IsAuthenticated`, [`IsStudent`](./backend/common/permissions/IsStudent.py#L3), [`CourseAccessPermission`](./backend/courses/permissions.py#L4)

---

#### `GET` /api/v1/courses/{course_code}/prerequisites/
**Summary:** List prerequisites for a course

- **Operation ID:** `api_v1_courses_prerequisites_retrieve`
- **Documentation:** [`backend_endpoints.md#L4197-L4225`](./backend_endpoints.md#L4197-L4225)
- **View/Handler/Consumer:** [`CourseViewSet`](./backend/courses/views/course.py#L21) (Lines 21-163)
- **Serializer(s):** [`CourseSerializer`](./backend/courses/serializers.py#L33) (Lines 33-64)
- **Primary Model:** [`Course`](./backend/courses/models.py#L7) (Lines 7-55)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), `IsAuthenticated`, [`IsStudent`](./backend/common/permissions/IsStudent.py#L3), [`CourseAccessPermission`](./backend/courses/permissions.py#L4)

---

#### `DELETE` /api/v1/courses/{course_code}/remove-prerequisite/
**Summary:** Remove a prerequisite from a course

- **Operation ID:** `api_v1_courses_remove_prerequisite_destroy`
- **Documentation:** [`backend_endpoints.md#L4230-L4270`](./backend_endpoints.md#L4230-L4270)
- **View/Handler/Consumer:** [`CourseViewSet`](./backend/courses/views/course.py#L21) (Lines 21-163)
- **Serializer(s):** [`CourseSerializer`](./backend/courses/serializers.py#L33) (Lines 33-64)
- **Primary Model:** [`Course`](./backend/courses/models.py#L7) (Lines 7-55)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), `IsAuthenticated`, [`IsStudent`](./backend/common/permissions/IsStudent.py#L3), [`CourseAccessPermission`](./backend/courses/permissions.py#L4)

---

#### `GET` /api/v1/courses/{course_course_code}/faculty/
**Summary:** List faculty assigned to course

- **Operation ID:** `api_v1_courses_faculty_list`
- **Documentation:** [`backend_endpoints.md#L4275-L4309`](./backend_endpoints.md#L4275-L4309)
- **View/Handler/Consumer:** [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) (Lines 12-65)
- **Serializer(s):** [`CourseFacultySerializer`](./backend/courses/serializers.py#L120) (Lines 120-129)
- **Primary Model:** [`CourseFaculty`](./backend/courses/models.py#L56) (Lines 56-79)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `POST` /api/v1/courses/{course_course_code}/faculty/
**Summary:** Assign faculty to a course

- **Operation ID:** `api_v1_courses_faculty_create`
- **Documentation:** [`backend_endpoints.md#L4312-L4392`](./backend_endpoints.md#L4312-L4392)
- **View/Handler/Consumer:** [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) (Lines 12-65)
- **Serializer(s):** [`CourseFacultySerializer`](./backend/courses/serializers.py#L120) (Lines 120-129)
- **Primary Model:** [`CourseFaculty`](./backend/courses/models.py#L56) (Lines 56-79)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `GET` /api/v1/courses/{course_course_code}/faculty/{id}/
**Summary:** Retrieve a faculty assignment detail

- **Operation ID:** `api_v1_courses_faculty_retrieve`
- **Documentation:** [`backend_endpoints.md#L4397-L4432`](./backend_endpoints.md#L4397-L4432)
- **View/Handler/Consumer:** [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) (Lines 12-65)
- **Serializer(s):** [`CourseFacultySerializer`](./backend/courses/serializers.py#L120) (Lines 120-129)
- **Primary Model:** [`CourseFaculty`](./backend/courses/models.py#L56) (Lines 56-79)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `PUT` /api/v1/courses/{course_course_code}/faculty/{id}/
**Summary:** Fully update a faculty assignment

- **Operation ID:** `api_v1_courses_faculty_update`
- **Documentation:** [`backend_endpoints.md#L4435-L4516`](./backend_endpoints.md#L4435-L4516)
- **View/Handler/Consumer:** [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) (Lines 12-65)
- **Serializer(s):** [`CourseFacultySerializer`](./backend/courses/serializers.py#L120) (Lines 120-129)
- **Primary Model:** [`CourseFaculty`](./backend/courses/models.py#L56) (Lines 56-79)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `PATCH` /api/v1/courses/{course_course_code}/faculty/{id}/
**Summary:** Partially update a faculty assignment

- **Operation ID:** `api_v1_courses_faculty_partial_update`
- **Documentation:** [`backend_endpoints.md#L4519-L4600`](./backend_endpoints.md#L4519-L4600)
- **View/Handler/Consumer:** [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) (Lines 12-65)
- **Serializer(s):** [`CourseFacultySerializer`](./backend/courses/serializers.py#L120) (Lines 120-129)
- **Primary Model:** [`CourseFaculty`](./backend/courses/models.py#L56) (Lines 56-79)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `DELETE` /api/v1/courses/{course_course_code}/faculty/{id}/
**Summary:** Delete a faculty assignment

- **Operation ID:** `api_v1_courses_faculty_destroy`
- **Documentation:** [`backend_endpoints.md#L4603-L4625`](./backend_endpoints.md#L4603-L4625)
- **View/Handler/Consumer:** [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) (Lines 12-65)
- **Serializer(s):** [`CourseFacultySerializer`](./backend/courses/serializers.py#L120) (Lines 120-129)
- **Primary Model:** [`CourseFaculty`](./backend/courses/models.py#L56) (Lines 56-79)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `PATCH` /api/v1/courses/{course_course_code}/faculty/{id}/deactivate/
**Summary:** Deactivate a faculty assignment

- **Operation ID:** `api_v1_courses_faculty_deactivate_partial_update`
- **Documentation:** [`backend_endpoints.md#L4630-L4709`](./backend_endpoints.md#L4630-L4709)
- **View/Handler/Consumer:** [`CourseFacultyViewSet`](./backend/courses/views/course_faculty.py#L12) (Lines 12-65)
- **Serializer(s):** [`CourseFacultySerializer`](./backend/courses/serializers.py#L120) (Lines 120-129)
- **Primary Model:** [`CourseFaculty`](./backend/courses/models.py#L56) (Lines 56-79)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `GET` /api/v1/courses/curriculum/
**Summary:** List all curricula

- **Operation ID:** `api_v1_courses_curriculum_list`
- **Documentation:** [`backend_endpoints.md#L4714-L4742`](./backend_endpoints.md#L4714-L4742)
- **View/Handler/Consumer:** [`CurriculumViewSet`](./backend/courses/views/curriculum.py#L16) (Lines 16-21)
- **Serializer(s):** [`CurriculumSerializer`](./backend/courses/serializers.py#L130) (Lines 130-134)
- **Primary Model:** [`Curriculum`](./backend/courses/models.py#L146) (Lines 146-160)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `POST` /api/v1/courses/curriculum/
**Summary:** Create a curriculum

- **Operation ID:** `api_v1_courses_curriculum_create`
- **Documentation:** [`backend_endpoints.md#L4745-L4820`](./backend_endpoints.md#L4745-L4820)
- **View/Handler/Consumer:** [`CurriculumViewSet`](./backend/courses/views/curriculum.py#L16) (Lines 16-21)
- **Serializer(s):** [`CurriculumSerializer`](./backend/courses/serializers.py#L130) (Lines 130-134)
- **Primary Model:** [`Curriculum`](./backend/courses/models.py#L146) (Lines 146-160)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `GET` /api/v1/courses/curriculum/{curriculum_pk}/levels/
**Summary:** List all levels under a curriculum

- **Operation ID:** `api_v1_courses_curriculum_levels_list`
- **Documentation:** [`backend_endpoints.md#L4825-L4856`](./backend_endpoints.md#L4825-L4856)
- **View/Handler/Consumer:** [`CurriculumLevelViewSet`](./backend/courses/views/curriculum.py#L23) (Lines 23-37)
- **Serializer(s):** [`CurriculumLevelSerializer`](./backend/courses/serializers.py#L135) (Lines 135-139)
- **Primary Model:** [`CurriculumLevel`](./backend/courses/models.py#L161) (Lines 161-175)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `POST` /api/v1/courses/curriculum/{curriculum_pk}/levels/
**Summary:** Create a curriculum level

- **Operation ID:** `api_v1_courses_curriculum_levels_create`
- **Documentation:** [`backend_endpoints.md#L4859-L4925`](./backend_endpoints.md#L4859-L4925)
- **View/Handler/Consumer:** [`CurriculumLevelViewSet`](./backend/courses/views/curriculum.py#L23) (Lines 23-37)
- **Serializer(s):** [`CurriculumLevelSerializer`](./backend/courses/serializers.py#L135) (Lines 135-139)
- **Primary Model:** [`CurriculumLevel`](./backend/courses/models.py#L161) (Lines 161-175)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `GET` /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/
**Summary:** List all slots under a level

- **Operation ID:** `api_v1_courses_curriculum_levels_slots_list`
- **Documentation:** [`backend_endpoints.md#L4930-L4968`](./backend_endpoints.md#L4930-L4968)
- **View/Handler/Consumer:** [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) (Lines 39-75)
- **Serializer(s):** [`CourseSlotSerializer`](./backend/courses/serializers.py#L140) (Lines 140-155)
- **Primary Model:** [`CourseSlot`](./backend/courses/models.py#L176) (Lines 176-198)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `POST` /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/
**Summary:** Create a course slot

- **Operation ID:** `api_v1_courses_curriculum_levels_slots_create`
- **Documentation:** [`backend_endpoints.md#L4971-L5062`](./backend_endpoints.md#L4971-L5062)
- **View/Handler/Consumer:** [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) (Lines 39-75)
- **Serializer(s):** [`CourseSlotSerializer`](./backend/courses/serializers.py#L140) (Lines 140-155)
- **Primary Model:** [`CourseSlot`](./backend/courses/models.py#L176) (Lines 176-198)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `GET` /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/
**Summary:** Retrieve a course slot

- **Operation ID:** `api_v1_courses_curriculum_levels_slots_retrieve`
- **Documentation:** [`backend_endpoints.md#L5067-L5106`](./backend_endpoints.md#L5067-L5106)
- **View/Handler/Consumer:** [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) (Lines 39-75)
- **Serializer(s):** [`CourseSlotSerializer`](./backend/courses/serializers.py#L140) (Lines 140-155)
- **Primary Model:** [`CourseSlot`](./backend/courses/models.py#L176) (Lines 176-198)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `PUT` /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/
**Summary:** Fully update a course slot

- **Operation ID:** `api_v1_courses_curriculum_levels_slots_update`
- **Documentation:** [`backend_endpoints.md#L5109-L5203`](./backend_endpoints.md#L5109-L5203)
- **View/Handler/Consumer:** [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) (Lines 39-75)
- **Serializer(s):** [`CourseSlotSerializer`](./backend/courses/serializers.py#L140) (Lines 140-155)
- **Primary Model:** [`CourseSlot`](./backend/courses/models.py#L176) (Lines 176-198)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `PATCH` /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/
**Summary:** Partially update a course slot

- **Operation ID:** `api_v1_courses_curriculum_levels_slots_partial_update`
- **Documentation:** [`backend_endpoints.md#L5206-L5300`](./backend_endpoints.md#L5206-L5300)
- **View/Handler/Consumer:** [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) (Lines 39-75)
- **Serializer(s):** [`CourseSlotSerializer`](./backend/courses/serializers.py#L140) (Lines 140-155)
- **Primary Model:** [`CourseSlot`](./backend/courses/models.py#L176) (Lines 176-198)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `DELETE` /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/
**Summary:** Delete a course slot

- **Operation ID:** `api_v1_courses_curriculum_levels_slots_destroy`
- **Documentation:** [`backend_endpoints.md#L5303-L5326`](./backend_endpoints.md#L5303-L5326)
- **View/Handler/Consumer:** [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) (Lines 39-75)
- **Serializer(s):** [`CourseSlotSerializer`](./backend/courses/serializers.py#L140) (Lines 140-155)
- **Primary Model:** [`CourseSlot`](./backend/courses/models.py#L176) (Lines 176-198)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `POST` /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/eligible-courses/
**Summary:** Add an eligible course to a slot

- **Operation ID:** `api_v1_courses_curriculum_levels_slots_eligible_courses_create`
- **Documentation:** [`backend_endpoints.md#L5331-L5398`](./backend_endpoints.md#L5331-L5398)
- **View/Handler/Consumer:** [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) (Lines 39-75)
- **Serializer(s):** [`CourseSlotSerializer`](./backend/courses/serializers.py#L140) (Lines 140-155)
- **Primary Model:** [`CourseSlot`](./backend/courses/models.py#L176) (Lines 176-198)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `DELETE` /api/v1/courses/curriculum/{curriculum_pk}/levels/{level_pk}/slots/{id}/eligible-courses/{course_code}/
**Summary:** Remove an eligible course from a slot

- **Operation ID:** `api_v1_courses_curriculum_levels_slots_eligible_courses_destroy`
- **Documentation:** [`backend_endpoints.md#L5403-L5427`](./backend_endpoints.md#L5403-L5427)
- **View/Handler/Consumer:** [`CourseSlotViewSet`](./backend/courses/views/curriculum.py#L39) (Lines 39-75)
- **Serializer(s):** [`CourseSlotSerializer`](./backend/courses/serializers.py#L140) (Lines 140-155)
- **Primary Model:** [`CourseSlot`](./backend/courses/models.py#L176) (Lines 176-198)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `GET` /api/v1/courses/curriculum/{curriculum_pk}/levels/{id}/
**Summary:** Retrieve a curriculum level

- **Operation ID:** `api_v1_courses_curriculum_levels_retrieve`
- **Documentation:** [`backend_endpoints.md#L5432-L5464`](./backend_endpoints.md#L5432-L5464)
- **View/Handler/Consumer:** [`CurriculumLevelViewSet`](./backend/courses/views/curriculum.py#L23) (Lines 23-37)
- **Serializer(s):** [`CurriculumLevelSerializer`](./backend/courses/serializers.py#L135) (Lines 135-139)
- **Primary Model:** [`CurriculumLevel`](./backend/courses/models.py#L161) (Lines 161-175)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `PUT` /api/v1/courses/curriculum/{curriculum_pk}/levels/{id}/
**Summary:** Fully update a curriculum level

- **Operation ID:** `api_v1_courses_curriculum_levels_update`
- **Documentation:** [`backend_endpoints.md#L5467-L5536`](./backend_endpoints.md#L5467-L5536)
- **View/Handler/Consumer:** [`CurriculumLevelViewSet`](./backend/courses/views/curriculum.py#L23) (Lines 23-37)
- **Serializer(s):** [`CurriculumLevelSerializer`](./backend/courses/serializers.py#L135) (Lines 135-139)
- **Primary Model:** [`CurriculumLevel`](./backend/courses/models.py#L161) (Lines 161-175)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `PATCH` /api/v1/courses/curriculum/{curriculum_pk}/levels/{id}/
**Summary:** Partially update a curriculum level

- **Operation ID:** `api_v1_courses_curriculum_levels_partial_update`
- **Documentation:** [`backend_endpoints.md#L5539-L5608`](./backend_endpoints.md#L5539-L5608)
- **View/Handler/Consumer:** [`CurriculumLevelViewSet`](./backend/courses/views/curriculum.py#L23) (Lines 23-37)
- **Serializer(s):** [`CurriculumLevelSerializer`](./backend/courses/serializers.py#L135) (Lines 135-139)
- **Primary Model:** [`CurriculumLevel`](./backend/courses/models.py#L161) (Lines 161-175)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `DELETE` /api/v1/courses/curriculum/{curriculum_pk}/levels/{id}/
**Summary:** Delete a curriculum level

- **Operation ID:** `api_v1_courses_curriculum_levels_destroy`
- **Documentation:** [`backend_endpoints.md#L5611-L5633`](./backend_endpoints.md#L5611-L5633)
- **View/Handler/Consumer:** [`CurriculumLevelViewSet`](./backend/courses/views/curriculum.py#L23) (Lines 23-37)
- **Serializer(s):** [`CurriculumLevelSerializer`](./backend/courses/serializers.py#L135) (Lines 135-139)
- **Primary Model:** [`CurriculumLevel`](./backend/courses/models.py#L161) (Lines 161-175)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `GET` /api/v1/courses/curriculum/{id}/
**Summary:** Retrieve a curriculum

- **Operation ID:** `api_v1_courses_curriculum_retrieve`
- **Documentation:** [`backend_endpoints.md#L5638-L5673`](./backend_endpoints.md#L5638-L5673)
- **View/Handler/Consumer:** [`CurriculumViewSet`](./backend/courses/views/curriculum.py#L16) (Lines 16-21)
- **Serializer(s):** [`CurriculumSerializer`](./backend/courses/serializers.py#L130) (Lines 130-134)
- **Primary Model:** [`Curriculum`](./backend/courses/models.py#L146) (Lines 146-160)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `PUT` /api/v1/courses/curriculum/{id}/
**Summary:** Fully update a curriculum

- **Operation ID:** `api_v1_courses_curriculum_update`
- **Documentation:** [`backend_endpoints.md#L5676-L5760`](./backend_endpoints.md#L5676-L5760)
- **View/Handler/Consumer:** [`CurriculumViewSet`](./backend/courses/views/curriculum.py#L16) (Lines 16-21)
- **Serializer(s):** [`CurriculumSerializer`](./backend/courses/serializers.py#L130) (Lines 130-134)
- **Primary Model:** [`Curriculum`](./backend/courses/models.py#L146) (Lines 146-160)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `PATCH` /api/v1/courses/curriculum/{id}/
**Summary:** Partially update a curriculum

- **Operation ID:** `api_v1_courses_curriculum_partial_update`
- **Documentation:** [`backend_endpoints.md#L5763-L5847`](./backend_endpoints.md#L5763-L5847)
- **View/Handler/Consumer:** [`CurriculumViewSet`](./backend/courses/views/curriculum.py#L16) (Lines 16-21)
- **Serializer(s):** [`CurriculumSerializer`](./backend/courses/serializers.py#L130) (Lines 130-134)
- **Primary Model:** [`Curriculum`](./backend/courses/models.py#L146) (Lines 146-160)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `DELETE` /api/v1/courses/curriculum/{id}/
**Summary:** Delete a curriculum

- **Operation ID:** `api_v1_courses_curriculum_destroy`
- **Documentation:** [`backend_endpoints.md#L5850-L5871`](./backend_endpoints.md#L5850-L5871)
- **View/Handler/Consumer:** [`CurriculumViewSet`](./backend/courses/views/curriculum.py#L16) (Lines 16-21)
- **Serializer(s):** [`CurriculumSerializer`](./backend/courses/serializers.py#L130) (Lines 130-134)
- **Primary Model:** [`Curriculum`](./backend/courses/models.py#L146) (Lines 146-160)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3)

---

#### `GET` /api/v1/courses/eligible-courses/
**Summary:** Get eligible courses for current student

- **Operation ID:** `api_v1_courses_eligible_courses_retrieve`
- **Documentation:** [`backend_endpoints.md#L5876-L5902`](./backend_endpoints.md#L5876-L5902)
- **View/Handler/Consumer:** [`CourseViewSet`](./backend/courses/views/course.py#L21) (Lines 21-163)
- **Serializer(s):** [`CourseSerializer`](./backend/courses/serializers.py#L33) (Lines 33-64)
- **Primary Model:** [`Course`](./backend/courses/models.py#L7) (Lines 7-55)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), `IsAuthenticated`, [`IsStudent`](./backend/common/permissions/IsStudent.py#L3), [`CourseAccessPermission`](./backend/courses/permissions.py#L4)

---

#### `GET` /api/v1/courses/enrollments/
**Summary:** List all enrollments

- **Operation ID:** `api_v1_courses_enrollments_list`
- **Documentation:** [`backend_endpoints.md#L5907-L5936`](./backend_endpoints.md#L5907-L5936)
- **View/Handler/Consumer:** [`EnrollmentViewSet`](./backend/courses/views/enrollment.py#L11) (Lines 11-72)
- **Serializer(s):** [`EnrollmentSerializer`](./backend/courses/serializers.py#L65) (Lines 65-119)
- **Primary Model:** [`Enrollment`](./backend/courses/models.py#L80) (Lines 80-120)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsAdminOrStudent`](./backend/common/permissions/IsAdminOrStudent.py#L3)

---

#### `POST` /api/v1/courses/enrollments/
**Summary:** Enroll a student in a course

- **Operation ID:** `api_v1_courses_enrollments_create`
- **Documentation:** [`backend_endpoints.md#L5939-L6018`](./backend_endpoints.md#L5939-L6018)
- **View/Handler/Consumer:** [`EnrollmentViewSet`](./backend/courses/views/enrollment.py#L11) (Lines 11-72)
- **Serializer(s):** [`EnrollmentSerializer`](./backend/courses/serializers.py#L65) (Lines 65-119)
- **Primary Model:** [`Enrollment`](./backend/courses/models.py#L80) (Lines 80-120)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsAdminOrStudent`](./backend/common/permissions/IsAdminOrStudent.py#L3)

---

#### `GET` /api/v1/courses/enrollments/{id}/
**Summary:** Retrieve an enrollment record

- **Operation ID:** `api_v1_courses_enrollments_retrieve`
- **Documentation:** [`backend_endpoints.md#L6023-L6059`](./backend_endpoints.md#L6023-L6059)
- **View/Handler/Consumer:** [`EnrollmentViewSet`](./backend/courses/views/enrollment.py#L11) (Lines 11-72)
- **Serializer(s):** [`EnrollmentSerializer`](./backend/courses/serializers.py#L65) (Lines 65-119)
- **Primary Model:** [`Enrollment`](./backend/courses/models.py#L80) (Lines 80-120)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsAdminOrStudent`](./backend/common/permissions/IsAdminOrStudent.py#L3)

---

#### `PUT` /api/v1/courses/enrollments/{id}/
**Summary:** Fully update an enrollment

- **Operation ID:** `api_v1_courses_enrollments_update`
- **Documentation:** [`backend_endpoints.md#L6062-L6150`](./backend_endpoints.md#L6062-L6150)
- **View/Handler/Consumer:** [`EnrollmentViewSet`](./backend/courses/views/enrollment.py#L11) (Lines 11-72)
- **Serializer(s):** [`EnrollmentSerializer`](./backend/courses/serializers.py#L65) (Lines 65-119)
- **Primary Model:** [`Enrollment`](./backend/courses/models.py#L80) (Lines 80-120)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsAdminOrStudent`](./backend/common/permissions/IsAdminOrStudent.py#L3)

---

#### `PATCH` /api/v1/courses/enrollments/{id}/
**Summary:** Partially update an enrollment

- **Operation ID:** `api_v1_courses_enrollments_partial_update`
- **Documentation:** [`backend_endpoints.md#L6153-L6241`](./backend_endpoints.md#L6153-L6241)
- **View/Handler/Consumer:** [`EnrollmentViewSet`](./backend/courses/views/enrollment.py#L11) (Lines 11-72)
- **Serializer(s):** [`EnrollmentSerializer`](./backend/courses/serializers.py#L65) (Lines 65-119)
- **Primary Model:** [`Enrollment`](./backend/courses/models.py#L80) (Lines 80-120)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsAdminOrStudent`](./backend/common/permissions/IsAdminOrStudent.py#L3)

---

#### `DELETE` /api/v1/courses/enrollments/{id}/
**Summary:** Delete an enrollment

- **Operation ID:** `api_v1_courses_enrollments_destroy`
- **Documentation:** [`backend_endpoints.md#L6244-L6265`](./backend_endpoints.md#L6244-L6265)
- **View/Handler/Consumer:** [`EnrollmentViewSet`](./backend/courses/views/enrollment.py#L11) (Lines 11-72)
- **Serializer(s):** [`EnrollmentSerializer`](./backend/courses/serializers.py#L65) (Lines 65-119)
- **Primary Model:** [`Enrollment`](./backend/courses/models.py#L80) (Lines 80-120)
- **Permissions:** [`IsAdmin`](./backend/common/permissions/IsAdmin.py#L3), [`IsAdminOrStudent`](./backend/common/permissions/IsAdminOrStudent.py#L3)

---

## Quiz Endpoints

| Method | Route | Operation ID | View / Class | Documentation Link |
|---|---|---|---|---|
| **`GET`** | `/api/v1/{course_code}/quiz/` | `api_v1_quiz_list` | [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) | [`backend_endpoints.md#L1211-L1243`](./backend_endpoints.md#L1211-L1243) |
| **`POST`** | `/api/v1/{course_code}/quiz/` | `api_v1_quiz_create` | [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) | [`backend_endpoints.md#L1246-L1388`](./backend_endpoints.md#L1246-L1388) |
| **`GET`** | `/api/v1/{course_code}/quiz/{id}/` | `api_v1_quiz_retrieve` | [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) | [`backend_endpoints.md#L1393-L1438`](./backend_endpoints.md#L1393-L1438) |
| **`PUT`** | `/api/v1/{course_code}/quiz/{id}/` | `api_v1_quiz_update` | [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) | [`backend_endpoints.md#L1441-L1586`](./backend_endpoints.md#L1441-L1586) |
| **`PATCH`** | `/api/v1/{course_code}/quiz/{id}/` | `api_v1_quiz_partial_update` | [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) | [`backend_endpoints.md#L1589-L1734`](./backend_endpoints.md#L1589-L1734) |
| **`DELETE`** | `/api/v1/{course_code}/quiz/{id}/` | `api_v1_quiz_destroy` | [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) | [`backend_endpoints.md#L1737-L1761`](./backend_endpoints.md#L1737-L1761) |
| **`POST`** | `/api/v1/{course_code}/quiz/{id}/grade/` | `api_v1_quiz_grade_create` | [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) | [`backend_endpoints.md#L1766-L1833`](./backend_endpoints.md#L1766-L1833) |
| **`GET`** | `/api/v1/{course_code}/quiz/{id}/my-grade/` | `api_v1_quiz_my_grade_retrieve` | [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) | [`backend_endpoints.md#L1838-L1871`](./backend_endpoints.md#L1838-L1871) |
| **`GET`** | `/api/v1/{course_code}/quiz/{id}/submissions/` | `api_v1_quiz_submissions_list` | [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) | [`backend_endpoints.md#L1876-L1911`](./backend_endpoints.md#L1876-L1911) |
| **`GET`** | `/api/v1/{course_code}/quiz/{id}/submissions/{submission_id}/` | `api_v1_quiz_submissions_retrieve` | [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) | [`backend_endpoints.md#L1916-L1979`](./backend_endpoints.md#L1916-L1979) |
| **`POST`** | `/api/v1/{course_code}/quiz/{id}/submit/` | `api_v1_quiz_submit_create` | [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) | [`backend_endpoints.md#L1984-L2058`](./backend_endpoints.md#L1984-L2058) |

### Details

#### `GET` /api/v1/{course_code}/quiz/
**Summary:** List quizzes for a course

- **Operation ID:** `api_v1_quiz_list`
- **Documentation:** [`backend_endpoints.md#L1211-L1243`](./backend_endpoints.md#L1211-L1243)
- **View/Handler/Consumer:** [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) (Lines 25-217)
- **Serializer(s):** [`QuizCreateUpdateSerializer`](./backend/quiz/serializers/quiz.py#L37) (Lines 37-79), [`QuizFacultyDetailSerializer`](./backend/quiz/serializers/quiz.py#L27) (Lines 27-36), [`QuizDetailSerializer`](./backend/quiz/serializers/quiz.py#L17) (Lines 17-26), [`QuizSubmissionSerializer`](./backend/quiz/serializers/submission.py#L20) (Lines 20-25), [`MyGradeSerializer`](./backend/quiz/serializers/submission.py#L59) (Lines 59-75), [`QuizSubmissionDetailSerializer`](./backend/quiz/serializers/submission.py#L42) (Lines 42-58), [`GradeEssaySerializer`](./backend/quiz/serializers/submission.py#L77) (Lines 77-81), [`QuizSubmitSerializer`](./backend/quiz/serializers/submission.py#L11) (Lines 11-13), [`QuizListSerializer`](./backend/quiz/serializers/quiz.py#L7) (Lines 7-16)
- **Primary Model:** [`Quiz`](./backend/quiz/models.py#L21) (Lines 21-48)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `POST` /api/v1/{course_code}/quiz/
**Summary:** Create a quiz with nested questions

- **Operation ID:** `api_v1_quiz_create`
- **Documentation:** [`backend_endpoints.md#L1246-L1388`](./backend_endpoints.md#L1246-L1388)
- **View/Handler/Consumer:** [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) (Lines 25-217)
- **Serializer(s):** [`QuizCreateUpdateSerializer`](./backend/quiz/serializers/quiz.py#L37) (Lines 37-79), [`QuizFacultyDetailSerializer`](./backend/quiz/serializers/quiz.py#L27) (Lines 27-36), [`QuizDetailSerializer`](./backend/quiz/serializers/quiz.py#L17) (Lines 17-26), [`QuizSubmissionSerializer`](./backend/quiz/serializers/submission.py#L20) (Lines 20-25), [`MyGradeSerializer`](./backend/quiz/serializers/submission.py#L59) (Lines 59-75), [`QuizSubmissionDetailSerializer`](./backend/quiz/serializers/submission.py#L42) (Lines 42-58), [`GradeEssaySerializer`](./backend/quiz/serializers/submission.py#L77) (Lines 77-81), [`QuizSubmitSerializer`](./backend/quiz/serializers/submission.py#L11) (Lines 11-13), [`QuizListSerializer`](./backend/quiz/serializers/quiz.py#L7) (Lines 7-16)
- **Primary Model:** [`Quiz`](./backend/quiz/models.py#L21) (Lines 21-48)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `GET` /api/v1/{course_code}/quiz/{id}/
**Summary:** Retrieve a quiz with its questions

- **Operation ID:** `api_v1_quiz_retrieve`
- **Documentation:** [`backend_endpoints.md#L1393-L1438`](./backend_endpoints.md#L1393-L1438)
- **View/Handler/Consumer:** [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) (Lines 25-217)
- **Serializer(s):** [`QuizCreateUpdateSerializer`](./backend/quiz/serializers/quiz.py#L37) (Lines 37-79), [`QuizFacultyDetailSerializer`](./backend/quiz/serializers/quiz.py#L27) (Lines 27-36), [`QuizDetailSerializer`](./backend/quiz/serializers/quiz.py#L17) (Lines 17-26), [`QuizSubmissionSerializer`](./backend/quiz/serializers/submission.py#L20) (Lines 20-25), [`MyGradeSerializer`](./backend/quiz/serializers/submission.py#L59) (Lines 59-75), [`QuizSubmissionDetailSerializer`](./backend/quiz/serializers/submission.py#L42) (Lines 42-58), [`GradeEssaySerializer`](./backend/quiz/serializers/submission.py#L77) (Lines 77-81), [`QuizSubmitSerializer`](./backend/quiz/serializers/submission.py#L11) (Lines 11-13), [`QuizListSerializer`](./backend/quiz/serializers/quiz.py#L7) (Lines 7-16)
- **Primary Model:** [`Quiz`](./backend/quiz/models.py#L21) (Lines 21-48)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `PUT` /api/v1/{course_code}/quiz/{id}/
**Summary:** Replace a quiz

- **Operation ID:** `api_v1_quiz_update`
- **Documentation:** [`backend_endpoints.md#L1441-L1586`](./backend_endpoints.md#L1441-L1586)
- **View/Handler/Consumer:** [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) (Lines 25-217)
- **Serializer(s):** [`QuizCreateUpdateSerializer`](./backend/quiz/serializers/quiz.py#L37) (Lines 37-79), [`QuizFacultyDetailSerializer`](./backend/quiz/serializers/quiz.py#L27) (Lines 27-36), [`QuizDetailSerializer`](./backend/quiz/serializers/quiz.py#L17) (Lines 17-26), [`QuizSubmissionSerializer`](./backend/quiz/serializers/submission.py#L20) (Lines 20-25), [`MyGradeSerializer`](./backend/quiz/serializers/submission.py#L59) (Lines 59-75), [`QuizSubmissionDetailSerializer`](./backend/quiz/serializers/submission.py#L42) (Lines 42-58), [`GradeEssaySerializer`](./backend/quiz/serializers/submission.py#L77) (Lines 77-81), [`QuizSubmitSerializer`](./backend/quiz/serializers/submission.py#L11) (Lines 11-13), [`QuizListSerializer`](./backend/quiz/serializers/quiz.py#L7) (Lines 7-16)
- **Primary Model:** [`Quiz`](./backend/quiz/models.py#L21) (Lines 21-48)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `PATCH` /api/v1/{course_code}/quiz/{id}/
**Summary:** Partially update a quiz

- **Operation ID:** `api_v1_quiz_partial_update`
- **Documentation:** [`backend_endpoints.md#L1589-L1734`](./backend_endpoints.md#L1589-L1734)
- **View/Handler/Consumer:** [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) (Lines 25-217)
- **Serializer(s):** [`QuizCreateUpdateSerializer`](./backend/quiz/serializers/quiz.py#L37) (Lines 37-79), [`QuizFacultyDetailSerializer`](./backend/quiz/serializers/quiz.py#L27) (Lines 27-36), [`QuizDetailSerializer`](./backend/quiz/serializers/quiz.py#L17) (Lines 17-26), [`QuizSubmissionSerializer`](./backend/quiz/serializers/submission.py#L20) (Lines 20-25), [`MyGradeSerializer`](./backend/quiz/serializers/submission.py#L59) (Lines 59-75), [`QuizSubmissionDetailSerializer`](./backend/quiz/serializers/submission.py#L42) (Lines 42-58), [`GradeEssaySerializer`](./backend/quiz/serializers/submission.py#L77) (Lines 77-81), [`QuizSubmitSerializer`](./backend/quiz/serializers/submission.py#L11) (Lines 11-13), [`QuizListSerializer`](./backend/quiz/serializers/quiz.py#L7) (Lines 7-16)
- **Primary Model:** [`Quiz`](./backend/quiz/models.py#L21) (Lines 21-48)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `DELETE` /api/v1/{course_code}/quiz/{id}/
**Summary:** Delete a quiz

- **Operation ID:** `api_v1_quiz_destroy`
- **Documentation:** [`backend_endpoints.md#L1737-L1761`](./backend_endpoints.md#L1737-L1761)
- **View/Handler/Consumer:** [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) (Lines 25-217)
- **Serializer(s):** [`QuizCreateUpdateSerializer`](./backend/quiz/serializers/quiz.py#L37) (Lines 37-79), [`QuizFacultyDetailSerializer`](./backend/quiz/serializers/quiz.py#L27) (Lines 27-36), [`QuizDetailSerializer`](./backend/quiz/serializers/quiz.py#L17) (Lines 17-26), [`QuizSubmissionSerializer`](./backend/quiz/serializers/submission.py#L20) (Lines 20-25), [`MyGradeSerializer`](./backend/quiz/serializers/submission.py#L59) (Lines 59-75), [`QuizSubmissionDetailSerializer`](./backend/quiz/serializers/submission.py#L42) (Lines 42-58), [`GradeEssaySerializer`](./backend/quiz/serializers/submission.py#L77) (Lines 77-81), [`QuizSubmitSerializer`](./backend/quiz/serializers/submission.py#L11) (Lines 11-13), [`QuizListSerializer`](./backend/quiz/serializers/quiz.py#L7) (Lines 7-16)
- **Primary Model:** [`Quiz`](./backend/quiz/models.py#L21) (Lines 21-48)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `POST` /api/v1/{course_code}/quiz/{id}/grade/
**Summary:** Grade an essay answer manually

- **Operation ID:** `api_v1_quiz_grade_create`
- **Documentation:** [`backend_endpoints.md#L1766-L1833`](./backend_endpoints.md#L1766-L1833)
- **View/Handler/Consumer:** [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) (Lines 25-217)
- **Serializer(s):** [`QuizCreateUpdateSerializer`](./backend/quiz/serializers/quiz.py#L37) (Lines 37-79), [`QuizFacultyDetailSerializer`](./backend/quiz/serializers/quiz.py#L27) (Lines 27-36), [`QuizDetailSerializer`](./backend/quiz/serializers/quiz.py#L17) (Lines 17-26), [`QuizSubmissionSerializer`](./backend/quiz/serializers/submission.py#L20) (Lines 20-25), [`MyGradeSerializer`](./backend/quiz/serializers/submission.py#L59) (Lines 59-75), [`QuizSubmissionDetailSerializer`](./backend/quiz/serializers/submission.py#L42) (Lines 42-58), [`GradeEssaySerializer`](./backend/quiz/serializers/submission.py#L77) (Lines 77-81), [`QuizSubmitSerializer`](./backend/quiz/serializers/submission.py#L11) (Lines 11-13), [`QuizListSerializer`](./backend/quiz/serializers/quiz.py#L7) (Lines 7-16)
- **Primary Model:** [`Quiz`](./backend/quiz/models.py#L21) (Lines 21-48)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `GET` /api/v1/{course_code}/quiz/{id}/my-grade/
**Summary:** Get own grade details

- **Operation ID:** `api_v1_quiz_my_grade_retrieve`
- **Documentation:** [`backend_endpoints.md#L1838-L1871`](./backend_endpoints.md#L1838-L1871)
- **View/Handler/Consumer:** [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) (Lines 25-217)
- **Serializer(s):** [`QuizCreateUpdateSerializer`](./backend/quiz/serializers/quiz.py#L37) (Lines 37-79), [`QuizFacultyDetailSerializer`](./backend/quiz/serializers/quiz.py#L27) (Lines 27-36), [`QuizDetailSerializer`](./backend/quiz/serializers/quiz.py#L17) (Lines 17-26), [`QuizSubmissionSerializer`](./backend/quiz/serializers/submission.py#L20) (Lines 20-25), [`MyGradeSerializer`](./backend/quiz/serializers/submission.py#L59) (Lines 59-75), [`QuizSubmissionDetailSerializer`](./backend/quiz/serializers/submission.py#L42) (Lines 42-58), [`GradeEssaySerializer`](./backend/quiz/serializers/submission.py#L77) (Lines 77-81), [`QuizSubmitSerializer`](./backend/quiz/serializers/submission.py#L11) (Lines 11-13), [`QuizListSerializer`](./backend/quiz/serializers/quiz.py#L7) (Lines 7-16)
- **Primary Model:** [`Quiz`](./backend/quiz/models.py#L21) (Lines 21-48)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `GET` /api/v1/{course_code}/quiz/{id}/submissions/
**Summary:** List all student submissions

- **Operation ID:** `api_v1_quiz_submissions_list`
- **Documentation:** [`backend_endpoints.md#L1876-L1911`](./backend_endpoints.md#L1876-L1911)
- **View/Handler/Consumer:** [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) (Lines 25-217)
- **Serializer(s):** [`QuizCreateUpdateSerializer`](./backend/quiz/serializers/quiz.py#L37) (Lines 37-79), [`QuizFacultyDetailSerializer`](./backend/quiz/serializers/quiz.py#L27) (Lines 27-36), [`QuizDetailSerializer`](./backend/quiz/serializers/quiz.py#L17) (Lines 17-26), [`QuizSubmissionSerializer`](./backend/quiz/serializers/submission.py#L20) (Lines 20-25), [`MyGradeSerializer`](./backend/quiz/serializers/submission.py#L59) (Lines 59-75), [`QuizSubmissionDetailSerializer`](./backend/quiz/serializers/submission.py#L42) (Lines 42-58), [`GradeEssaySerializer`](./backend/quiz/serializers/submission.py#L77) (Lines 77-81), [`QuizSubmitSerializer`](./backend/quiz/serializers/submission.py#L11) (Lines 11-13), [`QuizListSerializer`](./backend/quiz/serializers/quiz.py#L7) (Lines 7-16)
- **Primary Model:** [`Quiz`](./backend/quiz/models.py#L21) (Lines 21-48)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `GET` /api/v1/{course_code}/quiz/{id}/submissions/{submission_id}/
**Summary:** Get detailed student submission with questions and answers

- **Operation ID:** `api_v1_quiz_submissions_retrieve`
- **Documentation:** [`backend_endpoints.md#L1916-L1979`](./backend_endpoints.md#L1916-L1979)
- **View/Handler/Consumer:** [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) (Lines 25-217)
- **Serializer(s):** [`QuizCreateUpdateSerializer`](./backend/quiz/serializers/quiz.py#L37) (Lines 37-79), [`QuizFacultyDetailSerializer`](./backend/quiz/serializers/quiz.py#L27) (Lines 27-36), [`QuizDetailSerializer`](./backend/quiz/serializers/quiz.py#L17) (Lines 17-26), [`QuizSubmissionSerializer`](./backend/quiz/serializers/submission.py#L20) (Lines 20-25), [`MyGradeSerializer`](./backend/quiz/serializers/submission.py#L59) (Lines 59-75), [`QuizSubmissionDetailSerializer`](./backend/quiz/serializers/submission.py#L42) (Lines 42-58), [`GradeEssaySerializer`](./backend/quiz/serializers/submission.py#L77) (Lines 77-81), [`QuizSubmitSerializer`](./backend/quiz/serializers/submission.py#L11) (Lines 11-13), [`QuizListSerializer`](./backend/quiz/serializers/quiz.py#L7) (Lines 7-16)
- **Primary Model:** [`Quiz`](./backend/quiz/models.py#L21) (Lines 21-48)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

#### `POST` /api/v1/{course_code}/quiz/{id}/submit/
**Summary:** Submit quiz answers

- **Operation ID:** `api_v1_quiz_submit_create`
- **Documentation:** [`backend_endpoints.md#L1984-L2058`](./backend_endpoints.md#L1984-L2058)
- **View/Handler/Consumer:** [`QuizViewSet`](./backend/quiz/views/quiz.py#L25) (Lines 25-217)
- **Serializer(s):** [`QuizCreateUpdateSerializer`](./backend/quiz/serializers/quiz.py#L37) (Lines 37-79), [`QuizFacultyDetailSerializer`](./backend/quiz/serializers/quiz.py#L27) (Lines 27-36), [`QuizDetailSerializer`](./backend/quiz/serializers/quiz.py#L17) (Lines 17-26), [`QuizSubmissionSerializer`](./backend/quiz/serializers/submission.py#L20) (Lines 20-25), [`MyGradeSerializer`](./backend/quiz/serializers/submission.py#L59) (Lines 59-75), [`QuizSubmissionDetailSerializer`](./backend/quiz/serializers/submission.py#L42) (Lines 42-58), [`GradeEssaySerializer`](./backend/quiz/serializers/submission.py#L77) (Lines 77-81), [`QuizSubmitSerializer`](./backend/quiz/serializers/submission.py#L11) (Lines 11-13), [`QuizListSerializer`](./backend/quiz/serializers/quiz.py#L7) (Lines 7-16)
- **Primary Model:** [`Quiz`](./backend/quiz/models.py#L21) (Lines 21-48)
- **Permissions:** [`IsFacultyOrAdmin`](./backend/common/permissions/IsFacultyOrAdmin.py#L5), `IsAuthenticated`, [`IsEnroll`](./backend/common/permissions/IsEnroll.py#L4), [`IsFacultyOfCourse`](./backend/common/permissions/IsFacultyOfCourse.py#L5)

---

## Schema Endpoints

| Method | Route | Operation ID | View / Class | Documentation Link |
|---|---|---|---|---|
| **`GET`** | `/api/schema/` | `api_schema_retrieve` | `SpectacularAPIView` (Built-in) | [`backend_endpoints.md#L5-L39`](./backend_endpoints.md#L5-L39) |

### Details

#### `GET` /api/schema/

- **Operation ID:** `api_schema_retrieve`
- **Documentation:** [`backend_endpoints.md#L5-L39`](./backend_endpoints.md#L5-L39)
- **View/Handler:** `SpectacularAPIView` (Django Built-in)
- **Serializer:** *None / Direct response*
- **Primary Model:** *None / Raw data*
- **Permissions:** *Default / Public*

---

