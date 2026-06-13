package com.example.campus.RegisterSubjects.ui.registered


import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.campus.RegisterSubjects.model.Semester
import com.example.campus.RegisterSubjects.ui.components.SemesterTabs
import com.example.campus.RegisterSubjects.ui.components.SubjectCard

import com.example.campus.CampusHubApp
import androidx.compose.ui.platform.LocalContext

@Composable
fun RegisteredSubjectsScreen(
    onRegisterClick: (Semester) -> Unit,
    viewModel: RegisteredSubjectsViewModel = viewModel(
        factory = RegisteredSubjectsViewModel.Factory(
            (LocalContext.current.applicationContext as CampusHubApp).repository
        )
    )
) {

    val uiState by
    viewModel.uiState.collectAsState()

    LaunchedEffect(Unit) {
        viewModel.refresh()
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(
                Color(
                    0xFFF0F4F7
                )
            )
    ) {

        Column(
            modifier =
            Modifier.fillMaxSize()
        ) {

            Text(
                text = "My Subjects",
                modifier =
                Modifier.padding(
                    24.dp
                )
            )

            SemesterTabs(
                selectedSemester =
                uiState.semester,
                onSemesterSelected = {
                    viewModel.loadSemester(
                        it
                    )
                }
            )

            if (
                uiState.subjects.isEmpty()
            ) {

                Box(
                    modifier =
                    Modifier.fillMaxSize(),
                    contentAlignment =
                    Alignment.Center
                ) {

                    Text(
                        "No registered subjects yet"
                    )
                }

            } else {

                LazyColumn(
                    modifier =
                    Modifier
                        .fillMaxSize()
                        .padding(
                            horizontal =
                            14.dp
                        )
                ) {

                    items(
                        uiState.subjects
                    ) { subject ->

                        SubjectCard(
                            subject = subject,
                            showCheckmark = false
                        ) {}
                    }
                }
            }
        }

        Button(
            onClick = {

                onRegisterClick(
                    uiState.semester
                )
            },
            modifier =
            Modifier
                .align(
                    Alignment.BottomEnd
                )
                .padding(
                    20.dp
                )
        ) {
            Text("Register")
        }
    }
}