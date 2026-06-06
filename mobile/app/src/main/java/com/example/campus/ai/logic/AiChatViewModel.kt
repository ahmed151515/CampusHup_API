package com.example.campus.ai.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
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

class AiChatViewModel : ViewModel() {

    private val _uiState = MutableStateFlow(AiChatUiState())
    val uiState: StateFlow<AiChatUiState> = _uiState.asStateFlow()

    fun onInputChanged(text: String) {
        _uiState.value = _uiState.value.copy(inputText = text)
    }

    fun sendMessage() {
        val text = _uiState.value.inputText.trim()
        if (text.isBlank()) return

        // Add user message and clear input
        _uiState.value = _uiState.value.copy(
            messages = _uiState.value.messages + ChatMessage(text, isFromUser = true),
            inputText = "",
            isLoading = true
        )

        viewModelScope.launch {
            // TODO: replace this with your real AI API call
            // e.g. val response = aiRepository.sendMessage(text)
            val botReply = ChatMessage(
                text = "I received your message! (Connect AI here)",
                isFromUser = false
            )
            _uiState.value = _uiState.value.copy(
                messages = _uiState.value.messages + botReply,
                isLoading = false
            )
        }
    }

    fun onSuggestionClicked(suggestion: String) {
        _uiState.value = _uiState.value.copy(inputText = suggestion)
    }
}