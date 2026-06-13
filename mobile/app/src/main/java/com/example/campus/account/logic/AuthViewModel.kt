package com.example.campus.account.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import com.example.campus.core.model.User
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

// What the UI sees at any moment
data class AuthUiState(
    val isLoading: Boolean = false,
    val isLoggedIn: Boolean = false,
    val user: User? = null,
    val errorMessage: String? = null
)

class AuthViewModel(
    private val repository: CampusHubRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(AuthUiState())
    val uiState: StateFlow<AuthUiState> = _uiState

    // ── Login ─────────────────────────────────────────────
    fun login(collegeId: String, password: String) {
        if (collegeId.isBlank() || password.isBlank()) {
            _uiState.value = AuthUiState(errorMessage = "Please fill in all fields")
            return
        }

        viewModelScope.launch {
            _uiState.value = AuthUiState(isLoading = true)

            when (val result = repository.login(collegeId, password)) {
                is Result.Success -> loadProfile()
                is Result.Error   -> _uiState.value = AuthUiState(
                    errorMessage = result.message
                )
            }
        }
    }

    // ── Load profile after login ──────────────────────────
    private suspend fun loadProfile() {
        when (val result = repository.getMyProfile()) {
            is Result.Success -> _uiState.value = AuthUiState(
                isLoggedIn = true,
                user = result.data
            )
            is Result.Error -> _uiState.value = AuthUiState(
                isLoggedIn = true  // still logged in, profile just failed
            )
        }
    }

    // ── Logout ────────────────────────────────────────────
    fun logout() {
        viewModelScope.launch {
            repository.logout()
            _uiState.value = AuthUiState(isLoggedIn = false)
        }
    }

    // ── Clear error so it doesn't show again ─────────────
    fun clearError() {
        _uiState.value = _uiState.value.copy(errorMessage = null)
    }
}