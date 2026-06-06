package com.example.campus.RegisterSubjects.ui.components


import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.campus.RegisterSubjects.model.Semester

private val PetroleumBlue =
    Color(0xFF1A6B7B)

private val TabTextGray =
    Color(0xFF8A9BB0)

@Composable
fun SemesterTabs(
    selectedSemester: Semester,
    onSemesterSelected:
        (Semester) -> Unit
) {

    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(
                horizontal = 16.dp,
                vertical = 8.dp
            ),
        horizontalArrangement =
        Arrangement.spacedBy(8.dp)
    ) {

        Semester.values().forEach {
                semester ->

            val selected =
                semester ==
                        selectedSemester

            Surface(
                modifier = Modifier
                    .weight(1f)
                    .height(38.dp)
                    .clickable {
                        onSemesterSelected(
                            semester
                        )
                    },
                shape =
                RoundedCornerShape(
                    20.dp
                ),
                color =
                if (selected)
                    PetroleumBlue
                else
                    Color.White
            ) {

                Row(
                    verticalAlignment =
                    Alignment.CenterVertically,
                    horizontalArrangement =
                    Arrangement.Center,
                    modifier =
                    Modifier.fillMaxWidth()
                ) {

                    Text(
                        text =
                        when (
                            semester
                        ) {
                            Semester.FIRST ->
                                "First Semester"

                            Semester.SECOND ->
                                "Second Semester"

                            Semester.SUMMER ->
                                "Summer"
                        },
                        color =
                        if (selected)
                            Color.White
                        else
                            TabTextGray,
                        fontSize = 12.sp
                    )
                }
            }
        }
    }
}