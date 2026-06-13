package com.example.campus.core.network

import com.example.campus.core.model.*
import okhttp3.MultipartBody
import retrofit2.Response
import retrofit2.http.*

interface CampusHubApi {

    // ── Auth ──────────────────────────────────────────────
    @POST("api/v1/auth/login/")
    suspend fun login(
        @Body request: LoginRequest
    ): Response<LoginResponse>

    @POST("api/v1/auth/refresh/")
    suspend fun refreshToken(
        @Body request: RefreshRequest
    ): Response<LoginResponse>

    @POST("api/v1/auth/blacklist/")
    suspend fun logout(
        @Body request: RefreshRequest
    ): Response<Unit>

    // ── Profile ───────────────────────────────────────────

    //https://campus-hup-api--ahmedarafa20044.replit.app/api/v1/accounts/me/
    @GET("api/v1/accounts/me/")
    suspend fun getMyProfile(): Response<User>

    // ── Courses ───────────────────────────────────────────
    @GET("api/v1/courses/")
    suspend fun getCourses(): Response<List<Course>>

    @GET("api/v1/courses/{course_code}/")
    suspend fun getCourse(
        @Path("course_code") courseCode: String
    ): Response<Course>

    @GET("api/v2/departments/{code}/courses/")
    suspend fun getDepartmentCourses(
        @Path("code") departmentCode: String
    ): Response<List<Course>>

    // ── Assignments ───────────────────────────────────────
    @GET("api/v1/{course_code}/assignments/")
    suspend fun getAssignments(
        @Path("course_code") courseCode: String
    ): Response<List<Assignment>>

    @GET("api/v1/{course_code}/assignments/{id}/")
    suspend fun getAssignment(
        @Path("course_code") courseCode: String,
        @Path("id") id: Int
    ): Response<Assignment>

    @Multipart
    @POST("api/v1/{course_code}/assignments/{id}/submissions/")
    suspend fun submitAssignment(
        @Path("course_code") courseCode: String,
        @Path("id") assignmentId: Int,
        @Part file: MultipartBody.Part
    ): Response<Submission>

    @GET("api/v1/{course_code}/assignments/{assignment_pk}/submissions/")
    suspend fun getSubmissions(
        @Path("course_code")   courseCode: String,
        @Path("assignment_pk") assignmentPk: Int
    ): Response<List<Submission>>

    // ── Attendance ────────────────────────────────────────
    @POST("api/v1/{course_code}/attendance/")
    suspend fun markAttendance(
        @Path("course_code") courseCode: String,
        @Body request: MarkAttendanceRequest
    ): Response<AttendanceRecord>

    @GET("api/v1/{course_code}/attendance/me/")
    suspend fun getMyAttendance(
        @Path("course_code") courseCode: String
    ): Response<List<AttendanceRecord>>

    @GET("api/v1/{course_code}/attendance/code/")
    suspend fun getAttendanceCode(
        @Path("course_code") courseCode: String
    ): Response<AttendanceCodeResponse>

    // ── Announcements ─────────────────────────────────────
    @GET("api/v1/{course_code}/announcements/")
    suspend fun getAnnouncements(
        @Path("course_code") courseCode: String
    ): Response<List<Announcement>>

    // ── Course Materials (Books/PDFs) ──────────────────────
    @GET("api/v1/{course_code}/contents/")
    suspend fun getMaterials(
        @Path("course_code") courseCode: String
    ): Response<List<Material>>

    // ── Chat ───────────────────────────────────────────────
    @GET("api/v1/chat/")
    suspend fun getChatGroups(): Response<List<ChatGroup>>

    @GET("api/v1/chat/{group_id}/messages/")
    suspend fun getChatMessages(
        @Path("group_id") groupId: String
    ): Response<PaginatedMessages>

    // ── AI Chatbot ─────────────────────────────────────────
    @POST("api/v1/chatbot/chat/")
    suspend fun sendChatbotMessage(
        @Body request: ChatBotRequest
    ): Response<ChatBotResponse>

    // ── Enrollments and Prerequisites ──────────────────────
    @GET("api/v2/enrollments/")
    suspend fun getMyEnrollments(): Response<List<Enrollment>>

    @GET("api/v2/courses/{course_code}/enrollments/")
    suspend fun getEnrollments(
        @Path("course_code") courseCode: String
    ): Response<List<Enrollment>>

    @GET("api/v2/courses/eligible-courses/")
    suspend fun getEligibleCourses(): Response<EligibleCoursesResponse>

    @POST("api/v2/enrollments/")
    suspend fun enrollCourse(
        @Body request: EnrollmentRequest
    ): Response<Enrollment>

    @GET("api/v2/courses/{course_code}/prerequisites/")
    suspend fun getPrerequisites(
        @Path("course_code") courseCode: String
    ): Response<PrerequisitesResponse>

    // ── Quizzes ───────────────────────────────────────────
    @GET("api/v1/{course_code}/quiz/")
    suspend fun getQuizzes(
        @Path("course_code") courseCode: String
    ): Response<List<QuizList>>

    @GET("api/v1/{course_code}/quiz/{id}/")
    suspend fun getQuizDetail(
        @Path("course_code") courseCode: String,
        @Path("id") id: Int
    ): Response<QuizDetail>

    @POST("api/v1/{course_code}/quiz/{id}/start/")
    suspend fun startQuiz(
        @Path("course_code") courseCode: String,
        @Path("id") id: Int,
        @Body body: QuizDetail
    ): Response<QuizDetail>

    @POST("api/v1/{course_code}/quiz/{id}/submit/")
    suspend fun submitQuiz(
        @Path("course_code") courseCode: String,
        @Path("id") id: Int,
        @Body request: QuizSubmitRequest
    ): Response<QuizSubmitResponse>

    @GET("api/v1/{course_code}/quiz/{id}/my-grade/")
    suspend fun getMyGrade(
        @Path("course_code") courseCode: String,
        @Path("id") id: Int
    ): Response<QuizDetail>
}
