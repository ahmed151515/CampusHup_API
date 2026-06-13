package com.example.campus.quiz.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.shadow
import androidx.activity.ComponentActivity
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.campus.CampusHubApp
import com.example.campus.R
import com.example.campus.core.model.QuizDetail
import com.example.campus.quiz.logic.QuizDetailState
import com.example.campus.quiz.logic.QuizViewModel
import kotlinx.coroutines.delay

/**
 * Entry point for the quiz screen.
 *
 * Creates (or reuses) a [QuizViewModel] keyed by courseCode, loads the quiz
 * detail, and delegates rendering to [QuizContent] once data is available.
 *
 * @param courseCode  Course the quiz belongs to.
 * @param quizId      ID of the quiz to load.
 * @param onSubmitted Called with the submitted [QuizDetail] result after successful submission.
 * @param onBack      Called when the user presses "Previous" on the first question.
 */
import com.example.campus.core.model.QuizSubmitResponse

@Composable
fun QuizScreen(
    courseCode: String,
    quizId: Int,
    onSubmitted: (QuizSubmitResponse) -> Unit,
    onBack: () -> Unit
) {
    val context = LocalContext.current
    val app = context.applicationContext as CampusHubApp
    val activity = context as ComponentActivity

    val viewModel: QuizViewModel = viewModel(
        viewModelStoreOwner = activity,
        key = "quiz_$courseCode",
        factory = object : ViewModelProvider.Factory {
            override fun <T : androidx.lifecycle.ViewModel> create(modelClass: Class<T>): T {
                @Suppress("UNCHECKED_CAST")
                return QuizViewModel(app.repository, courseCode) as T
            }
        }
    )

    val detailState by viewModel.detailState.collectAsStateWithLifecycle()
    val answers by viewModel.answers.collectAsStateWithLifecycle()

    // Load quiz detail on first composition
    LaunchedEffect(quizId) {
        viewModel.loadQuizDetail(quizId)
    }

    // Navigate away when submitted
    LaunchedEffect(detailState) {
        if (detailState is QuizDetailState.Submitted) {
            onSubmitted((detailState as QuizDetailState.Submitted).result)
        }
    }

    when (val state = detailState) {
        is QuizDetailState.Idle,
        is QuizDetailState.Loading -> {
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator()
            }
        }

        is QuizDetailState.Error -> {
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(state.message, color = MaterialTheme.colorScheme.error)
                    Spacer(Modifier.height(8.dp))
                    Button(onClick = { viewModel.loadQuizDetail(quizId) }) {
                        Text("Retry")
                    }
                }
            }
        }

        is QuizDetailState.Success -> {
            QuizContent(
                quiz = state.quiz,
                answers = answers,
                onSelectAnswer = { qId, choice -> viewModel.selectAnswer(qId, choice) },
                onSubmit = { viewModel.submitQuiz(quizId) },
                onBack = onBack
            )
        }

        is QuizDetailState.Submitted -> {
            // LaunchedEffect above handles navigation; show spinner briefly
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator()
            }
        }
    }
}

// ── Internal UI ───────────────────────────────────────────────────────────────

@Composable
private fun QuizContent(
    quiz: QuizDetail,
    answers: Map<Int, Int>,          // questionId → selectedChoice (1-4)
    onSelectAnswer: (Int, Int) -> Unit,
    onSubmit: () -> Unit,
    onBack: () -> Unit
) {
    var currentQuestionIndex by remember { mutableStateOf(0) }
    // Timer counts down from duration_minutes
    var timeLeft by remember { mutableStateOf(quiz.durationMinutes * 60) }

    LaunchedEffect(Unit) {
        while (timeLeft > 0) {
            delay(1000)
            timeLeft--
        }
        onSubmit() // auto-submit when time expires
    }

    val minutes = timeLeft / 60
    val seconds = timeLeft % 60
    if (quiz.questions.isEmpty()) {
        Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
            Text("No questions in this quiz.", color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        return
    }

    val currentQuestion = quiz.questions[currentQuestionIndex]
    val selectedChoice = answers[currentQuestion.id] // 1-4 or null

    val options = listOf(
        currentQuestion.choice1,
        currentQuestion.choice2,
        currentQuestion.choice3,
        currentQuestion.choice4
    )

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .padding(horizontal = 16.dp)
            .verticalScroll(rememberScrollState())
    ) {
        Spacer(modifier = Modifier.height(20.dp))

        Text(
            text = quiz.title,
            fontSize = 22.sp,
            fontWeight = FontWeight.Bold,
            color = MaterialTheme.colorScheme.onBackground
        )

        Spacer(modifier = Modifier.height(16.dp))

        LinearProgressIndicator(
            progress = { (currentQuestionIndex + 1).toFloat() / quiz.questions.size },
            modifier = Modifier
                .fillMaxWidth()
                .height(6.dp),
            color = MaterialTheme.colorScheme.primary,
            trackColor = MaterialTheme.colorScheme.surfaceVariant
        )

        Spacer(modifier = Modifier.height(12.dp))

        // ── Timer + question counter ─────────────────────────────────────────
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Icon(
                painter = painterResource(id = R.drawable.ic_timer),
                contentDescription = "Timer",
                tint = if (timeLeft < 300) MaterialTheme.colorScheme.error
                       else MaterialTheme.colorScheme.onSurfaceVariant
            )
            Spacer(modifier = Modifier.width(6.dp))
            Text(
                text = String.format("%02d:%02d", minutes, seconds),
                color = if (timeLeft < 300) MaterialTheme.colorScheme.error
                        else MaterialTheme.colorScheme.onSurfaceVariant,
                fontSize = 14.sp
            )
            Spacer(modifier = Modifier.weight(1f))
            Text(
                text = "${currentQuestionIndex + 1}/${quiz.questions.size}",
                fontSize = 14.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }

        Spacer(modifier = Modifier.height(20.dp))

        // ── Question card ────────────────────────────────────────────────────
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .shadow(6.dp, RoundedCornerShape(16.dp))
                .background(MaterialTheme.colorScheme.surface, RoundedCornerShape(16.dp))
                .padding(16.dp)
        ) {
            Text(
                text = currentQuestion.text,
                fontSize = 16.sp,
                fontWeight = FontWeight.Medium,
                color = MaterialTheme.colorScheme.onSurface
            )
            Spacer(modifier = Modifier.height(16.dp))

            options.forEachIndexed { index, option ->
                if (option.isNotBlank()) {
                    val choiceNumber = index + 1 // API uses 1-based choice numbers
                    val isSelected = selectedChoice == choiceNumber
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(vertical = 6.dp)
                            .shadow(if (isSelected) 4.dp else 2.dp, RoundedCornerShape(12.dp))
                            .background(
                                if (isSelected) MaterialTheme.colorScheme.primaryContainer
                                else MaterialTheme.colorScheme.surface,
                                RoundedCornerShape(12.dp)
                            )
                            .clickable { onSelectAnswer(currentQuestion.id, choiceNumber) }
                            .padding(14.dp)
                    ) {
                        Text(
                            text = option,
                            fontSize = 14.sp,
                            color = if (isSelected) MaterialTheme.colorScheme.onPrimaryContainer
                            else MaterialTheme.colorScheme.onSurface
                        )
                    }
                }
            }
        }

        Spacer(modifier = Modifier.height(24.dp))

        // ── Navigation buttons ───────────────────────────────────────────────
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            OutlinedButton(
                onClick = {
                    if (currentQuestionIndex > 0) currentQuestionIndex--
                    else onBack()
                },
                modifier = Modifier
                    .weight(1f)
                    .height(48.dp),
                shape = RoundedCornerShape(12.dp)
            ) {
                Text("Previous")
            }

            Button(
                onClick = {
                    if (currentQuestionIndex < quiz.questions.size - 1) currentQuestionIndex++
                    else onSubmit()
                },
                modifier = Modifier
                    .weight(1f)
                    .height(48.dp),
                shape = RoundedCornerShape(12.dp),
                colors = ButtonDefaults.buttonColors(
                    containerColor = MaterialTheme.colorScheme.primary
                )
            ) {
                Text(
                    if (currentQuestionIndex == quiz.questions.size - 1) "Submit" else "Next"
                )
            }
        }

        Spacer(modifier = Modifier.height(24.dp))
    }
}