package com.example.campus.notification.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.example.campus.book.model.NotificationsDetails

@Composable
fun NotificationScreen(notifications: List<NotificationsDetails>, navController: NavHostController) {
    val todayNotifications = notifications.take(notifications.size / 2)
    val thisWeekNotifications = notifications.drop(notifications.size / 2)

    Column(
        modifier = Modifier
            .statusBarsPadding()
            .padding(start = 10.dp, end = 10.dp, bottom = 10.dp, top = 16.dp)
    ) {
        Text(
            text = "Notifications",
            modifier = Modifier.padding(6.dp),
            fontSize = 30.sp,
            fontWeight = FontWeight.Bold,
            color = MaterialTheme.colorScheme.onBackground
        )

        LazyColumn(
            modifier = Modifier
                .fillMaxWidth()
                .fillMaxHeight()
                .padding(top = 16.dp)
        ) {
            if (todayNotifications.isNotEmpty()) {
                item {
                    SectionHeader(title = "Today")
                }
                items(todayNotifications) {
                    NotificationBox(it.type, it.subject, navController = navController)
                }
            }
            if (thisWeekNotifications.isNotEmpty()) {
                item {
                    SectionHeader(title = "This Week")
                }
                items(thisWeekNotifications) {
                    NotificationBox(it.type, it.subject, navController = navController)
                }
            }
        }
    }
}

@Composable
private fun SectionHeader(title: String) {
    Text(
        text = title,
        color = MaterialTheme.colorScheme.onBackground,
        fontWeight = FontWeight.Bold,
        fontSize = 17.sp,
        modifier = Modifier.padding(start = 8.dp, top = 20.dp, bottom = 8.dp)
    )
}
