package com.example.campus

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.campus.ui.theme.SubjectGreen
import com.example.campus.ui.theme.SubjectTeal

@Composable
fun HomeScreen(
    onBooksClick: () -> Unit = {},
    onSheetsClick: () -> Unit = {},
    onQuizzesClick: () -> Unit = {}
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .verticalScroll(rememberScrollState())
    ) {
        Spacer(modifier = Modifier.height(16.dp))

        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 12.dp),
            horizontalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            InfoCard(
                title = "Registered Subjects",
                value = "5+",
                modifier = Modifier.weight(1f),
                isCheck = true
            )
            InfoCard(
                title = "Unsolved Sheets",
                value = "4+",
                modifier = Modifier.weight(1f),
                isCheck = false
            )
        }

        Spacer(modifier = Modifier.height(20.dp))

        Text(
            text = "Subjects",
            fontSize = 18.sp,
            fontWeight = FontWeight.Bold,
            color = MaterialTheme.colorScheme.onBackground,
            modifier = Modifier.padding(start = 12.dp)
        )

        Spacer(modifier = Modifier.height(12.dp))

        Column {
            SubjectItem(
                title = "Image Processing",
                color = SubjectTeal,
                onBooksClick = onBooksClick,
                onSheetsClick = onSheetsClick,
                onQuizzesClick = onQuizzesClick
            )
            SubjectItem(
                title = "Compiler Design",
                color = SubjectGreen,
                onBooksClick = onBooksClick,
                onSheetsClick = onSheetsClick,
                onQuizzesClick = onQuizzesClick
            )
            SubjectItem(
                title = "Advanced Database",
                color = SubjectTeal,
                onBooksClick = onBooksClick,
                onSheetsClick = onSheetsClick,
                onQuizzesClick = onQuizzesClick
            )
            SubjectItem(
                title = "Software Engineering",
                color = SubjectGreen,
                onBooksClick = onBooksClick,
                onSheetsClick = onSheetsClick,
                onQuizzesClick = onQuizzesClick
            )
        }

        Spacer(modifier = Modifier.height(16.dp))
    }
}

@Composable
fun InfoCard(
    title: String,
    value: String,
    modifier: Modifier,
    isCheck: Boolean
) {
    Box(
        modifier = modifier
            .background(MaterialTheme.colorScheme.surfaceVariant, RoundedCornerShape(10.dp))
            .padding(12.dp)
    ) {
        Column {
            Text(text = title, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Spacer(modifier = Modifier.height(6.dp))
            Text(
                text = value,
                fontSize = 18.sp,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onBackground
            )
        }
    }
}

@Composable
fun SubjectItem(
    title: String,
    color: androidx.compose.ui.graphics.Color,
    onBooksClick: () -> Unit = {},
    onSheetsClick: () -> Unit = {},
    onQuizzesClick: () -> Unit = {}
) {
    Column(
        modifier = Modifier.fillMaxWidth(),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth(0.7f)
                .padding(vertical = 6.dp)
        ) {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(color, RoundedCornerShape(topStart = 8.dp, topEnd = 8.dp))
                    .padding(vertical = 25.dp),
                contentAlignment = Alignment.Center
            ) {
                Text(
                    text = title,
                    color = androidx.compose.ui.graphics.Color.White,
                    fontSize = 16.sp,
                    fontWeight = FontWeight.Medium
                )
            }
            Spacer(modifier = Modifier.height(2.dp))
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(2.dp),
                horizontalArrangement = Arrangement.spacedBy(2.dp)
            ) {
                SubjectButton("Books", color) { onBooksClick() }
                Spacer(modifier = Modifier.width(2.dp))
                SubjectButton("Sheets", color) { onSheetsClick() }
                Spacer(modifier = Modifier.width(2.dp))
                SubjectButton("Quizzes", color) { onQuizzesClick() }
            }
        }
    }
}

@Composable
fun RowScope.SubjectButton(
    text: String,
    color: androidx.compose.ui.graphics.Color,
    onClick: () -> Unit
) {
    Button(
        onClick = onClick,
        modifier = Modifier
            .weight(1f)
            .height(40.dp),
        shape = RoundedCornerShape(0.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = color,
            contentColor = androidx.compose.ui.graphics.Color.White
        ),
        elevation = ButtonDefaults.buttonElevation(0.dp)
    ) {
        Text(text = text, fontSize = 14.sp)
    }
}
