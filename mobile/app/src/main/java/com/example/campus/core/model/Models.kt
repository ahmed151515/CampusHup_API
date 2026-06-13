package com.example.campus.core.model

import android.os.Parcelable
import com.google.gson.annotations.SerializedName
import kotlinx.parcelize.Parcelize


// ── Auth ──────────────────────────────────────────
data class LoginRequest(
    @SerializedName("college_id") val collegeId: String,
    @SerializedName("password")   val password: String
)

data class LoginResponse(
    @SerializedName("access")  val access: String,
    @SerializedName("refresh") val refresh: String
)

data class RefreshRequest(
    @SerializedName("refresh") val refresh: String
)

// ── student profile──────────────────────────────────────────

data class StudentProfile(
    @SerializedName("join_date_year")   val joinDateYear: Int?,
    @SerializedName("gpa")              val gpa: String?,
)

// ── User ──────────────────────────────────────────
data class User(
    @SerializedName("college_id")           val collegeId: String,
    @SerializedName("first_name")           val firstName: String,
    @SerializedName("last_name")            val lastName: String,
    @SerializedName("email")                val email: String,
    @SerializedName("department")           val department: String?,
    @SerializedName("student_profile")      val studentProfile: StudentProfile?,
)

// ── Course ────────────────────────────────────────
data class Course(
    @SerializedName("course_code") val code: String,
    @SerializedName("course_name") val name: String,
    @SerializedName("description") val description: String?,
    @SerializedName("department")  val department: String?,
    @SerializedName("credit_hours") val creditHours: Int?,
    @SerializedName("is_active")   val isActive: Boolean?
)

// ── Assignment ────────────────────────────────────
@Parcelize
data class Assignment(
    @SerializedName("id")          val id: Int,
    @SerializedName("title")       val title: String,
    @SerializedName("description") val description: String,
    @SerializedName("due_date")    val dueDate: String,
    @SerializedName("max_grade")   val maxGrade: String,
    @SerializedName("file")        val file: String?
) : Parcelable

// ── Submission ────────────────────────────────────
data class Submission(
    @SerializedName("id")           val id: Int,
    @SerializedName("assignment")   val assignment: Int,
    @SerializedName("student")      val student: String,
    @SerializedName("file")         val file: String,
    @SerializedName("submitted_at") val submittedAt: String,
    @SerializedName("grade")        val grade: String?,
    @SerializedName("feedback")     val feedback: String?
)

// ── Attendance ────────────────────────────────────
data class MarkAttendanceRequest(
    @SerializedName("code") val code: String
)

data class AttendanceRecord(
    @SerializedName("id")         val id: Int,
    @SerializedName("session")    val session: String?,
    @SerializedName("student")    val student: String,
    @SerializedName("status")     val status: String,
    @SerializedName("marked_at")  val markedAt: String
)

data class AttendanceCodeResponse(
    @SerializedName("code")       val code: String,
    @SerializedName("expires_at") val expiresAt: String
)

// ── Announcement ──────────────────────────────────
data class Announcement(
    @SerializedName("id")         val id: Int,
    @SerializedName("title")      val title: String,
    @SerializedName("content")    val content: String,
    @SerializedName("created_at") val createdAt: String
)

// ── Material ──────────────────────────────────────
data class Material(
    @SerializedName("id")          val id: Int,
    @SerializedName("title")       val title: String,
    @SerializedName("file")        val file: String,        // URL to PDF
    @SerializedName("thumbnail")   val thumbnail: String?,  // URL to thumbnail image
    @SerializedName("uploaded_at") val uploadedAt: String
)

// ── Chat Group ─────────────────────────────────────
data class ChatGroup(
    @SerializedName("id")                 val id: Int,
    @SerializedName("course_code")        val courseCode: String,
    @SerializedName("course_name")        val courseName: String
)

// ── Chat Message ───────────────────────────────────
data class MessageSender(
    @SerializedName("college_id") val collegeId: String,
    @SerializedName("full_name")  val fullName: String
)

data class Message(
    @SerializedName("id")         val id: Int,
    @SerializedName("content")    val content: String,
    @SerializedName("sender")     val sender: MessageSender,
    @SerializedName("created_at") val createdAt: String
)

data class PaginatedMessages(
    @SerializedName("count")    val count: Int,
    @SerializedName("next")     val next: String?,
    @SerializedName("previous") val previous: String?,
    @SerializedName("results")  val results: List<Message>
)

// ── AI Chatbot ─────────────────────────────────────
data class ChatBotRequest(
    @SerializedName("message") val query: String
)

data class ChatBotResponse(
    @SerializedName("response") val response: String
)

// ── Enrollment ────────────────────────────────────
data class Enrollment(
    @SerializedName("id") val id: Int,
    @SerializedName("student") val student: String,
    @SerializedName("student_name") val studentName: String?,
    @SerializedName("course") val course: String,
    @SerializedName("status") val status: String,
    @SerializedName("grade") val grade: String?,
    @SerializedName("enrolled_at") val enrolledAt: String
)

data class EnrollmentRequest(
    @SerializedName("student") val student: String,
    @SerializedName("course") val course: String,
    @SerializedName("status") val status: String = "active"
)

// ── Prerequisites & Eligibility ───────────────────
data class PrerequisitesResponse(
    @SerializedName("prerequisites") val prerequisites: List<String>
)

data class EligibleCoursesResponse(
    @SerializedName("eligible_courses") val eligibleCourses: List<EligibleCourse>
)

data class EligibleCourse(
    @SerializedName("course_code") val courseCode: String
)

// ── Quiz List (compact) ──
data class QuizList(
    @SerializedName("id")               val id: Int,
    @SerializedName("title")            val title: String,
    @SerializedName("description")      val description: String?,
    @SerializedName("duration_minutes") val durationMinutes: Int,
    @SerializedName("question_count")   val questionCount: Int
)

// ── Question (no correct_choice - student safe) ──
data class Question(
    @SerializedName("id")       val id: Int,
    @SerializedName("text")     val text: String,
    @SerializedName("order")    val order: Int,
    @SerializedName("marks")    val marks: Int,
    @SerializedName("choice_1") val choice1: String,
    @SerializedName("choice_2") val choice2: String,
    @SerializedName("choice_3") val choice3: String,
    @SerializedName("choice_4") val choice4: String
)

// ── Quiz Detail (full with questions) ──
data class QuizDetail(
    @SerializedName("id")               val id: Int,
    @SerializedName("title")            val title: String,
    @SerializedName("description")      val description: String?,
    @SerializedName("duration_minutes") val durationMinutes: Int,
    @SerializedName("questions")        val questions: List<Question>
)

// ── Submit answer payload ──
data class SubmitAnswer(
    @SerializedName("question_id")      val questionId: Int,
    @SerializedName("selected_choice")  val selectedChoice: Int
)

data class QuizSubmitRequest(
    @SerializedName("answers") val answers: List<SubmitAnswer>
)

data class QuizSubmitResponse(
    @SerializedName("score") val score: Double,
    @SerializedName("total") val total: Double
)
