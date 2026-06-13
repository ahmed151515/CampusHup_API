package com.example.campus.RegisterSubjects.ui.components


import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.AssistChip
import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.material3.MaterialTheme
import com.example.campus.RegisterSubjects.model.Subject
import com.example.campus.RegisterSubjects.model.SubjectStatus

@Composable
fun SubjectCard(
    subject: Subject,
    showCheckmark: Boolean = true,
    onClick: () -> Unit
) {

    val borderColor =
        when (subject.status) {
            SubjectStatus.MANDATORY ->
                Color(0xFF1A6B7B)

            SubjectStatus.OPTIONAL ->
                Color(0xFF3D7FD4)

            SubjectStatus.LOCKED ->
                Color(0xFFE05C5C)

            SubjectStatus.SELECTED ->
                Color(0xFF1A6B7B)
        }

    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(bottom = 10.dp)
            .clickable { onClick() },
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface
        )
    ) {

        Column {

            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(4.dp)
                    .background(borderColor)
            )

            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(16.dp),
                verticalAlignment =
                Alignment.Top
            ) {

                Column(
                    modifier =
                    Modifier.weight(1f)
                ) {

                    Text(
                        text = subject.name
                    )

                    Spacer(
                        modifier =
                        Modifier.height(4.dp)
                    )

                    Text(
                        text = subject.code,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )

                    Spacer(
                        modifier =
                        Modifier.height(12.dp)
                    )

                    Text(
                        text =
                        "${subject.creditHours} cr. hrs",
                        color =
                        MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }

                Column(
                    horizontalAlignment =
                    Alignment.End
                ) {

                    if (
                        showCheckmark &&
                        subject.isSelected
                    ) {

                        Icon(
                            imageVector =
                            Icons.Default.CheckCircle,
                            contentDescription =
                            null,
                            tint =
                            Color(
                                0xFF1A6B7B
                            )
                        )

                        Spacer(
                            modifier =
                            Modifier.height(
                                8.dp
                            )
                        )
                    }

                    when (
                        subject.status
                    ) {

                        SubjectStatus.MANDATORY -> {

                            AssistChip(
                                onClick = {},
                                label = {
                                    Text(
                                        "Mandatory"
                                    )
                                }
                            )
                        }

                        SubjectStatus.OPTIONAL -> {

                            AssistChip(
                                onClick = {},
                                label = {
                                    Text(
                                        "Optional"
                                    )
                                }
                            )
                        }

                        SubjectStatus.LOCKED -> {

                            AssistChip(
                                onClick = {},
                                label = {
                                    Text(
                                        "Locked"
                                    )
                                }
                            )
                        }

                        SubjectStatus.SELECTED -> {}
                    }
                }
            }
        }
    }
}