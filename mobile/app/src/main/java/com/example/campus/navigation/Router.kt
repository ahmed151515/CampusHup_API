package com.example.campus.navigation

sealed class Routes(val route: String) {
    data object LoginScreen : Routes("loginScreen")
    data object HomeScreen : Routes("homeScreen")

    data object AccountScreen : Routes("accountScreen")
    data object NotificationScreen : Routes("notificationScreen")

    data object BookScreen : Routes("bookScreen/{courseCode}") {
        fun createRoute(courseCode: String) = "bookScreen/$courseCode"
    }

    data object AllBooksScreen : Routes("allBooksScreen")
    data object AllAssignmentsScreen : Routes("allAssignmentsScreen")

    data object BookReaderScreen : Routes("bookReaderScreen/{pdfUrl}") {
        fun createRoute(pdfUrl: String): String =
            "bookReaderScreen/${java.net.URLEncoder.encode(pdfUrl, "UTF-8")}"
    }

    data object QuizListScreen : Routes("quizListScreen/{courseCode}") {
        fun createRoute(courseCode: String) = "quizListScreen/$courseCode"
    }

    data object QuizScreen : Routes("quizScreen/{courseCode}/{quizId}") {
        fun createRoute(courseCode: String, quizId: Int) = "quizScreen/$courseCode/$quizId"
    }

    data object QuizResultScreen : Routes("quizResultScreen/{courseCode}") {
        fun createRoute(courseCode: String) = "quizResultScreen/$courseCode"
    }

    data object ReviewScreen : Routes("reviewScreen/{courseCode}") {
        fun createRoute(courseCode: String) = "reviewScreen/$courseCode"
    }

    data object SheetsScreen : Routes("sheetsScreen")
    data object SheetScreen : Routes("sheetScreen")
    data object SheetEditorScreen : Routes("sheetEditorScreen")
    data object SheetReviewScreen : Routes("sheetReviewScreen")
    data object AiChatScreen : Routes("aiChatScreen")

    data object CommunityScreen : Routes("communityScreen")

    // Chat: /chatScreen/{groupId}/{groupName}
    data object ChatScreen : Routes("chatScreen/{groupId}/{groupName}") {
        fun createRoute(groupId: String, groupName: String): String =
            "chatScreen/${groupId}/${groupName.encodeForRoute()}"
    }

    data object RegisterSubjectsScreen : Routes("registerSubjectsScreen")
    data object AttendanceScreen : Routes("attendanceScreen")

    // Announcements per course
    data object AnnouncementsScreen : Routes("announcementsScreen/{courseCode}") {
        fun createRoute(courseCode: String) = "announcementsScreen/$courseCode"
    }

    // Assignments per course
    data object AssignmentsScreen : Routes("assignmentsScreen/{courseCode}") {
        fun createRoute(courseCode: String) = "assignmentsScreen/$courseCode"
    }

    // Assignment detail + submit
    data object AssignmentDetailScreen : Routes("assignmentDetailScreen/{courseCode}/{assignmentId}") {
        fun createRoute(courseCode: String, assignmentId: Int) =
            "assignmentDetailScreen/$courseCode/$assignmentId"
    }
}

// Simple URL encoding to handle spaces/special chars in group names
fun String.encodeForRoute(): String =
    java.net.URLEncoder.encode(this, "UTF-8").replace("+", "%20")

fun String.decodeFromRoute(): String =
    java.net.URLDecoder.decode(this, "UTF-8")