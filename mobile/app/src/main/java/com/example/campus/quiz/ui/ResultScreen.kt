package com.example.campus.quiz.ui


import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.*
import androidx.compose.ui.unit.sp
import androidx.compose.ui.unit.dp
import androidx.compose.runtime.livedata.observeAsState
import com.example.campus.quiz.logic.QuizViewModel


@Composable
fun ResultScreen(
    viewModel: QuizViewModel,
    onSeeResults: () -> Unit,
    onBackHome: () -> Unit
) {
    val result by viewModel.result.observeAsState()

    result?.let {
        Column(
            modifier = Modifier.fillMaxSize(),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            Text("Your Score")
            Text("${it.score}/${it.total}", fontSize = 32.sp)

            Spacer(modifier = Modifier.height(20.dp))

            Button(onClick = onSeeResults) {
                Text("See your Results")
            }

            Spacer(modifier = Modifier.height(10.dp))

            Button(onClick = onBackHome) {
                Text("Back to Home")
            }
        }
    }
}