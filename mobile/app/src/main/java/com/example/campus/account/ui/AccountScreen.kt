package com.example.campus.account.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.unit.dp
import androidx.navigation.NavHostController
import com.example.campus.account.ui.components.AcademicInfo
import com.example.campus.account.ui.components.CardsGrid
import com.example.campus.account.ui.components.SubjectRegistrationButton
import com.example.campus.account.ui.components.UserInfo

@Composable
fun AccountScreen(
    AccountImageURL: String,
    AccountName: String,
    AccountID: String,
    Major: String,
    Advisor: String,
    gpa: String,
    year: String,
    currentCredits: Int,
    totalCredits: Int,
    subjects: String,
    onClick: () -> Unit,
    MajorIcon: Painter? = null,
    AdvisorIcon: Painter? = null,
    navController: NavHostController
) {
    Column(
        verticalArrangement = Arrangement.SpaceBetween,
        horizontalAlignment = Alignment.CenterHorizontally,
        modifier = Modifier
            .statusBarsPadding()
            .background(MaterialTheme.colorScheme.background)
            .padding(10.dp)
            .verticalScroll(rememberScrollState())
    ) {
        UserInfo(AccountImageURL, AccountName, AccountID)
        CardsGrid(
            gpa = gpa,
            currentCredits = currentCredits,
            totalCredits = totalCredits,
            subjects = subjects,
            year = year
        )
        AcademicInfo(Major, Advisor)
        SubjectRegistrationButton(onClick)
    }
}