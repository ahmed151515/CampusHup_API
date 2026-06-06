package com.example.campus.quiz.logic

import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.campus.quiz.model.Question
import com.example.campus.quiz.model.Quiz
import com.example.campus.quiz.model.Result
import kotlinx.coroutines.launch

class QuizViewModel : ViewModel() {

    var quizzes = MutableLiveData<List<Quiz>>()
    var questions = MutableLiveData<List<Question>>()
    var result = MutableLiveData<Result>()

    fun fetchQuizzes() {

        fun fetchQuizzes() {
            quizzes.value = listOf(
                Quiz(1, "Quiz 1", "Start"),
                Quiz(2, "Quiz 2", "Solved")
            )
        }

        /* viewModelScope.launch {
            //This part I will delete it after setting API right
            try {
                quizzes.value = RetrofitClient.api.getQuizzes()
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }*/
    }

    fun fetchQuestions(quizId: Int) {
        viewModelScope.launch {
            try {
                questions.value = RetrofitClient.api.getQuestions(quizId)
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    fun submitAnswers(answers: Map<Int, String>) {
        viewModelScope.launch {
            try {
                result.value = RetrofitClient.api.submitAnswers(answers)
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

}