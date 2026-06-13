package com.example.campus.quiz.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import com.example.campus.core.model.QuizDetail
import com.example.campus.core.model.QuizList
import com.example.campus.core.model.SubmitAnswer
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

import com.example.campus.core.model.QuizSubmitResponse

sealed class QuizListState {
    object Loading : QuizListState()
    data class Success(val quizzes: List<QuizList>) : QuizListState()
    data class Error(val message: String) : QuizListState()
}

sealed class QuizDetailState {
    object Idle : QuizDetailState()
    object Loading : QuizDetailState()
    data class Success(val quiz: QuizDetail) : QuizDetailState()
    data class Error(val message: String) : QuizDetailState()
    data class Submitted(val quiz: QuizDetail, val result: QuizSubmitResponse) : QuizDetailState()
}

class QuizViewModel(
    private val repository: CampusHubRepository,
    private val courseCode: String
) : ViewModel() {

    private val _listState = MutableStateFlow<QuizListState>(QuizListState.Loading)
    val listState: StateFlow<QuizListState> = _listState

    private val _detailState = MutableStateFlow<QuizDetailState>(QuizDetailState.Idle)
    val detailState: StateFlow<QuizDetailState> = _detailState

    // Selected answers: questionId → selectedChoice (1-4)
    private val _answers = MutableStateFlow<Map<Int, Int>>(emptyMap())
    val answers: StateFlow<Map<Int, Int>> = _answers

    init { loadQuizzes() }

    fun loadQuizzes(forceRefresh: Boolean = false) {
        if (!forceRefresh && _listState.value is QuizListState.Success) return
        viewModelScope.launch {
            _listState.value = QuizListState.Loading
            when (val result = repository.getQuizzes(courseCode)) {
                is Result.Success -> _listState.value = QuizListState.Success(result.data)
                is Result.Error   -> _listState.value = QuizListState.Error(result.message)
            }
        }
    }

    fun loadQuizDetail(id: Int) {
        _answers.value = emptyMap() // reset answers for new quiz
        viewModelScope.launch {
            _detailState.value = QuizDetailState.Loading
            when (val result = repository.getQuizDetail(courseCode, id)) {
                is Result.Success -> _detailState.value = QuizDetailState.Success(result.data)
                is Result.Error   -> _detailState.value = QuizDetailState.Error(result.message)
            }
        }
    }

    fun selectAnswer(questionId: Int, choice: Int) {
        _answers.value = _answers.value.toMutableMap().also { it[questionId] = choice }
    }

    fun submitQuiz(quizId: Int) {
        // Save the current quiz detail before submitting so we can show it later
        val currentQuiz = (_detailState.value as? QuizDetailState.Success)?.quiz

        val answerList = _answers.value.map { (qId, choice) ->
            SubmitAnswer(questionId = qId, selectedChoice = choice)
        }
        viewModelScope.launch {
            _detailState.value = QuizDetailState.Loading
            when (val result = repository.submitQuiz(courseCode, quizId, answerList)) {
                is Result.Success -> {
                    if (currentQuiz != null) {
                        _detailState.value = QuizDetailState.Submitted(currentQuiz, result.data)
                    } else {
                        _detailState.value = QuizDetailState.Error("Quiz detail lost during submission.")
                    }
                }
                is Result.Error   -> _detailState.value = QuizDetailState.Error(result.message)
            }
        }
    }

    fun resetDetail() {
        _detailState.value = QuizDetailState.Idle
        _answers.value = emptyMap()
    }
}