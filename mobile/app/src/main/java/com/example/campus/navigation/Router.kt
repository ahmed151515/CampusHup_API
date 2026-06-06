package com.example.campus.navigation

sealed class Routes(val route: String) {
    data object LoginScreen : Routes("loginScreen")
    data object HomeScreen : Routes("homeScreen")

    data object AccountScreen : Routes("accountScreen")
    data object NotificationScreen : Routes("notificationScreen")
    data object BookScreen : Routes("bookScreen")
    data object BookReaderScreen : Routes("bookReaderScreen")
    data object QuizScreen : Routes("quizScreen")
    data object QuizListScreen : Routes("quizListScreen")
    data object QuizResultScreen : Routes("quizResultScreen")
    data object ReviewScreen : Routes("reviewScreen")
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
}

// Simple URL encoding to handle spaces/special chars in group names
fun String.encodeForRoute(): String =
    java.net.URLEncoder.encode(this, "UTF-8").replace("+", "%20")

fun String.decodeFromRoute(): String =
    java.net.URLDecoder.decode(this, "UTF-8")