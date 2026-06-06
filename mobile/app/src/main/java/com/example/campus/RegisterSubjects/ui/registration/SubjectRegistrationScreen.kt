package com.example.campus.RegisterSubjects.ui.registration


import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.campus.RegisterSubjects.model.Semester
import com.example.campus.RegisterSubjects.model.Subject
import com.example.campus.RegisterSubjects.model.SubjectStatus
import com.example.campus.RegisterSubjects.ui.components.SemesterTabs
import com.example.campus.RegisterSubjects.ui.components.SubjectCard
import com.example.campus.RegisterSubjects.ui.components.SummaryBar

@Composable
fun SubjectRegistrationScreen(
    initialSemester: Semester,
    onBack: () -> Unit,
    viewModel: SubjectRegistrationViewModel =
        viewModel()
) {

    val uiState by
    viewModel.uiState.collectAsState()

    var lockedSubject by remember {
        mutableStateOf<Subject?>(null)
    }

    LaunchedEffect(Unit) {
        viewModel.initialize(
            initialSemester
        )
    }

    Scaffold(
        bottomBar = {

            SummaryBar(
                selectedCount =
                uiState.selectedCount,
                totalCredits =
                uiState.totalCredits,
                onClear = {
                    viewModel.clearSelection()
                },
                onSave = {
                    onBack()
                }
            )
        }
    ) { padding ->

        Column(
            modifier = Modifier
                .fillMaxSize()
                .background(
                    Color(
                        0xFFF0F4F7
                    )
                )
                .padding(padding)
        ) {

            Text(
                text =
                "Subject Registration",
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

            LazyColumn(
                modifier =
                Modifier
                    .fillMaxSize()
                    .padding(
                        horizontal =
                        14.dp
                    ),
                verticalArrangement =
                Arrangement.spacedBy(
                    2.dp
                )
            ) {

                items(
                    uiState.subjects
                ) { subject ->

                    SubjectCard(
                        subject = subject
                    ) {

                        if (
                            subject.status ==
                            SubjectStatus.LOCKED
                        ) {

                            lockedSubject =
                                subject

                        } else {

                            viewModel
                                .toggleSubject(
                                    subject
                                )
                        }
                    }
                }
            }
        }
    }

    lockedSubject?.let { subject ->

        AlertDialog(
            onDismissRequest = {
                lockedSubject = null
            },
            title = {
                Text(
                    "Subject Locked"
                )
            },
            text = {
                Text(
                    "\"${subject.name}\" is locked and cannot be selected at this time."
                )
            },
            confirmButton = {

                TextButton(
                    onClick = {
                        lockedSubject =
                            null
                    }
                ) {
                    Text("OK")
                }
            }
        )
    }
}