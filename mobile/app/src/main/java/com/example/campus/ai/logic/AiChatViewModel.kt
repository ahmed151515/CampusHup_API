package com.example.campus.ai.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import com.example.campus.ai.model.ChatMessage
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class AiChatUiState(
    val messages: List<ChatMessage> = listOf(
        ChatMessage("Hi! I'm your Campus AI assistant. How can I help you?", isFromUser = false)
    ),
    val inputText: String = "",
    val isLoading: Boolean = false
)

class AiChatViewModel(
    private val repository: CampusHubRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(AiChatUiState())
    val uiState: StateFlow<AiChatUiState> = _uiState.asStateFlow()

    fun onInputChanged(text: String) {
        _uiState.value = _uiState.value.copy(inputText = text)
    }

    fun sendMessage() {
        val text = _uiState.value.inputText.trim()
        if (text.isBlank()) return

        // Add user message and clear input immediately for responsive feel
        _uiState.value = _uiState.value.copy(
            messages = _uiState.value.messages + ChatMessage(text, isFromUser = true),
            inputText = "",
            isLoading = true
        )

        viewModelScope.launch {
            when (val result = repository.sendChatbotMessage(text)) {
                is Result.Success -> {
                    val botReply = ChatMessage(
                        text = result.data.response,
                        isFromUser = false
                    )
                    _uiState.value = _uiState.value.copy(
                        messages = _uiState.value.messages + botReply,
                        isLoading = false
                    )
                }
                is Result.Error -> {
                    val errorReply = ChatMessage(
                        text = "Sorry, I couldn't connect right now. Please try again.",
                        isFromUser = false
                    )
                    _uiState.value = _uiState.value.copy(
                        messages = _uiState.value.messages + errorReply,
                        isLoading = false
                    )
                }
            }
        }
    }

    fun onSuggestionClicked(suggestion: String) {
        _uiState.value = _uiState.value.copy(inputText = suggestion)
    }

    class Factory(
        private val repository: CampusHubRepository
    ) : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T =
            AiChatViewModel(repository) as T
    }
}