package com.example.campus.RegisterSubjects.ui.components


import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.wrapContentWidth
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

@Composable
fun SummaryBar(
    selectedCount: Int,
    totalCredits: Int,
    onClear: () -> Unit,
    onSave: () -> Unit
) {

    Surface(
        shadowElevation = 8.dp
    ) {

        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            horizontalArrangement =
            Arrangement.spacedBy(
                8.dp
            )
        ) {

            Text(
                text =
                "Selected: $selectedCount · $totalCredits cr. hrs",
                modifier =
                Modifier.weight(1f)
            )

            Button(
                onClick = onClear,
                colors =
                ButtonDefaults.buttonColors(
                    containerColor =
                    Color(
                        0xFFD0D8E4
                    ),
                    contentColor =
                    Color(
                        0xFF5A6A7E
                    )
                )
            ) {
                Text("Clear")
            }

            Button(
                onClick = onSave,
                colors =
                ButtonDefaults.buttonColors(
                    containerColor =
                    Color(
                        0xFF1A6B7B
                    )
                )
            ) {
                Text("Save")
            }
        }
    }
}