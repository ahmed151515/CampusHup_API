package com.example.campus.account.logic

sealed interface AccountUiState {
    object Loading : AccountUiState

    data class Success(
        val accountName: String,
        val accountId: String,
        val major: String,
        val gpa: String,
        val year: String,
//        val accountImageUrl: String,
        val advisor: String,
        val currentCredits: Int,
        val totalCredits: Int,
        val subjects: String
    ) : AccountUiState

    data class Error(val message: String) : AccountUiState
}