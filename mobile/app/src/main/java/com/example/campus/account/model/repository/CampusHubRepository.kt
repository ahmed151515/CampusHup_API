package com.example.campus.account.model.repository

import com.example.campus.core.local.TokenDataStore
import com.example.campus.core.model.*
import com.example.campus.core.network.CampusHubApi
import com.example.campus.core.network.RetrofitInstance
import com.example.campus.chat.logic.ChatWebSocketClient
import kotlinx.coroutines.runBlocking
import okhttp3.MultipartBody

// Wraps every API response so the ViewModel never deals with raw Response<>
sealed class Result<out T> {
    data class Success<T>(val data: T) : Result<T>()
    data class Error(val message: String) : Result<Nothing>()
}

class CampusHubRepository(
    private val api: CampusHubApi,
    val tokenStore: TokenDataStore
) {

    suspend fun getMyCollegeId(): String? {
        val token = tokenStore.getAccessToken() ?: return null
        return try {
            val parts = token.split(".")
            if (parts.size == 3) {
                val payload = String(android.util.Base64.decode(parts[1], android.util.Base64.URL_SAFE))
                org.json.JSONObject(payload).optString("college_id", null)
            } else null
        } catch (e: Exception) { null }
    }

    // ── Auth ──────────────────────────────────────────────
    suspend fun login(collegeId: String, password: String): Result<LoginResponse> {
        return try {
            val response = api.login(LoginRequest(collegeId, password))
            if (response.isSuccessful) {
                val body = response.body()!!
                tokenStore.saveTokens(body.access, body.refresh)
                Result.Success(body)
            } else {
                Result.Error("Wrong ID or password (${response.code()})")
            }
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun logout() {
        val refresh = tokenStore.getRefreshToken() ?: return
        try { api.logout(RefreshRequest(refresh)) } catch (_: Exception) {}
        tokenStore.clearTokens()
    }

    // ── Profile ───────────────────────────────────────────
    suspend fun getMyProfile(): Result<User> {
        return try {
            val response = api.getMyProfile()
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    // ── Courses ───────────────────────────────────────────
    suspend fun getCourses(): Result<List<Course>> {
        return try {
            val response = api.getCourses()
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun getDepartmentCourses(deptCode: String): Result<List<Course>> {
        return try {
            val response = api.getDepartmentCourses(deptCode)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    // ── Enrollments & Prerequisites ───────────────────────
    suspend fun getEnrollments(courseCode: String): Result<List<Enrollment>> {
        return try {
            val response = api.getEnrollments(courseCode)
            if (response.isSuccessful) Result.Success(response.body() ?: emptyList())
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun enrollInCourse(courseCode: String, studentId: String): Result<Enrollment> {
        return try {
            val response = api.enrollCourse(EnrollmentRequest(student = studentId, course = courseCode))
            if (response.isSuccessful && response.body() != null) Result.Success(response.body()!!)
            else {
                val errorBody = response.errorBody()?.string() ?: "Error ${response.code()}"
                Result.Error(errorBody)
            }
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun getPrerequisites(courseCode: String): Result<List<String>> {
        return try {
            val response = api.getPrerequisites(courseCode)
            if (response.isSuccessful) Result.Success(response.body()?.prerequisites ?: emptyList())
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun getEligibleCourses(): Result<List<String>> {
        return try {
            val response = api.getEligibleCourses()
            if (response.isSuccessful) {
                val codes = response.body()?.eligibleCourses?.map { it.courseCode } ?: emptyList()
                Result.Success(codes)
            } else {
                Result.Error("Error ${response.code()}")
            }
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun getMyEnrollments(): Result<List<Enrollment>> {
        return try {
            val response = api.getMyEnrollments()
            if (response.isSuccessful) Result.Success(response.body() ?: emptyList())
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    // ── Assignments ───────────────────────────────────────
    suspend fun getAssignments(courseCode: String): Result<List<Assignment>> {
        return try {
            val response = api.getAssignments(courseCode)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun getAssignment(courseCode: String, id: Int): Result<Assignment> {
        return try {
            val response = api.getAssignment(courseCode, id)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun getAssignmentDetail(courseCode: String, id: Int): Result<Assignment> {
        return try {
            val response = api.getAssignment(courseCode, id)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    // ── WebSocket ─────────────────────────────────────────
    suspend fun getChatWebSocket(courseCode: String): ChatWebSocketClient? {
        val client = RetrofitInstance.okHttpClient ?: return null
        val token = tokenStore.getAccessToken() ?: return null
        return ChatWebSocketClient(client, courseCode, token)
    }

    suspend fun submitAssignment(
        courseCode: String,
        assignmentPk: Int,
        file: MultipartBody.Part
    ): Result<Submission> {
        return try {
            val response = api.submitAssignment(courseCode, assignmentPk, file)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}: ${response.errorBody()?.string()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun getSubmissions(courseCode: String, assignmentPk: Int): Result<List<Submission>> {
        return try {
            val response = api.getSubmissions(courseCode, assignmentPk)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    // ── Attendance ────────────────────────────────────────
    suspend fun markAttendance(
        courseCode: String,
        code: String
    ): Result<AttendanceRecord> {
        return try {
            val response = api.markAttendance(
                courseCode,
                MarkAttendanceRequest(code)
            )
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}: ${response.errorBody()?.string()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun getMyAttendance(courseCode: String): Result<List<AttendanceRecord>> {
        return try {
            val response = api.getMyAttendance(courseCode)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    // ── Announcements ─────────────────────────────────────
    suspend fun getAnnouncements(courseCode: String): Result<List<Announcement>> {
        return try {
            val response = api.getAnnouncements(courseCode)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    // ── Course Materials (Books/PDFs) ─────────────────────
    suspend fun getMaterials(courseCode: String): Result<List<Material>> {
        return try {
            val response = api.getMaterials(courseCode)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    // ── Chat ──────────────────────────────────────────────
    suspend fun getChatGroups(): Result<List<ChatGroup>> {
        return try {
            val response = api.getChatGroups()
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun getChatMessages(groupId: String): Result<PaginatedMessages> {
        return try {
            val response = api.getChatMessages(groupId)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    // ── AI Chatbot ────────────────────────────────────────
    suspend fun sendChatbotMessage(query: String): Result<ChatBotResponse> {
        return try {
            val response = api.sendChatbotMessage(ChatBotRequest(query))
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    // ── Quizzes ───────────────────────────────────────────
    suspend fun getQuizzes(courseCode: String): Result<List<QuizList>> {
        return try {
            val response = api.getQuizzes(courseCode)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun getQuizDetail(courseCode: String, id: Int): Result<QuizDetail> {
        return try {
            val response = api.getQuizDetail(courseCode, id)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun startQuiz(courseCode: String, id: Int, body: QuizDetail): Result<QuizDetail> {
        return try {
            val response = api.startQuiz(courseCode, id, body)
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }

    suspend fun submitQuiz(
        courseCode: String,
        id: Int,
        answers: List<SubmitAnswer>
    ): Result<QuizSubmitResponse> {
        return try {
            val response = api.submitQuiz(courseCode, id, QuizSubmitRequest(answers))
            if (response.isSuccessful) Result.Success(response.body()!!)
            else Result.Error("Error ${response.code()}")
        } catch (e: Exception) {
            Result.Error("No internet connection")
        }
    }
}
