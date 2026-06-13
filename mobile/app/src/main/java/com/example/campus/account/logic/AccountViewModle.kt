package com.example.campus.account.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import com.example.campus.core.model.User
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

class AccountViewModel(
    private val repository: CampusHubRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow<AccountUiState>(AccountUiState.Loading)
    val uiState: StateFlow<AccountUiState> = _uiState.asStateFlow()

    init {
        fetchProfile()
    }

    fun fetchProfile() {
        viewModelScope.launch {
            _uiState.value = AccountUiState.Loading
            val result = repository.getMyProfile()

            when (result) {
                is Result.Success -> {
                    _uiState.value = mapUserToUiState(result.data)
                }
                is Result.Error -> {
                    _uiState.value = AccountUiState.Error(result.message)
                }
            }
        }
    }

    private fun mapUserToUiState(user: User): AccountUiState.Success {
        val joinYear = user.studentProfile?.joinDateYear ?: 2020
        val currentYear = java.util.Calendar.getInstance().get(java.util.Calendar.YEAR)
        val academicYear = (currentYear - joinYear + 1).coerceAtLeast(1).toString()

        return AccountUiState.Success(
            accountName = "${user.firstName} ${user.lastName}",
            accountId = user.collegeId,
            major = user.department ?: "Undeclared",
            gpa = user.studentProfile?.gpa ?: "0.00",
            year = academicYear,

            // Default values for missing API fields
            advisor = "Dr. Smith",
            currentCredits = 50,
            totalCredits = 160,
            subjects = "4"
        )
    }
}