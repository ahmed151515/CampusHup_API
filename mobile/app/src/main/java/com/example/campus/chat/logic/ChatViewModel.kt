package com.example.campus.chat.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import com.example.campus.chat.model.Message
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import java.text.SimpleDateFormat
import java.util.*

// Per-group ViewModel — loads real messages from API, then allows local sending
class ChatViewModel(
    private val groupId: String,
    private val repository: CampusHubRepository
) : ViewModel() {

    private val _messages = MutableStateFlow<List<Message>>(emptyList())
    val messages = _messages.asStateFlow()

    private var webSocketClient: ChatWebSocketClient? = null

    private var myCollegeId: String = ""

    init {
        viewModelScope.launch {
            myCollegeId = repository.getMyCollegeId() ?: ""
            loadMessages()
            initWebSocket()
        }
    }

    private fun initWebSocket() {
        viewModelScope.launch {
            webSocketClient = repository.getChatWebSocket(groupId)
            webSocketClient?.connect()
            
            // Listen for new messages coming from the WebSocket
            webSocketClient?.incomingMessages?.collect { incomingMsg ->
                val currentList = _messages.value
                // Make sure we don't add duplicates
                if (currentList.none { it.id == incomingMsg.id }) {
                    val finalMsg = incomingMsg.copy(
                        senderId = if (incomingMsg.senderId == myCollegeId) "me" else incomingMsg.senderId
                    )
                    _messages.value = currentList + finalMsg
                }
            }
        }
    }

    private fun loadMessages() {
        viewModelScope.launch {
            when (val result = repository.getChatMessages(groupId)) {
                is Result.Success -> {
                    // Reverse the paginated list to show oldest first (top to bottom)
                    val apiMessages = result.data.results.map { apiMsg ->
                        val time = try {
                            apiMsg.createdAt.substringAfter("T").take(5)
                        } catch (_: Exception) { "" }
                        Message(
                            id         = apiMsg.id.toString(),
                            senderId   = if (apiMsg.sender.collegeId == myCollegeId) "me" else apiMsg.sender.collegeId,
                            senderName = apiMsg.sender.fullName,
                            text       = apiMsg.content,
                            time       = time
                        )
                    }.reversed()
                    _messages.value = apiMessages
                }
                is Result.Error -> {
                    _messages.value = listOf(
                        Message(
                            id         = "system-error",
                            senderId   = "system",
                            senderName = "System",
                            text       = "Could not load messages. Check your connection.",
                            time       = ""
                        )
                    )
                }
            }
        }
    }

    fun sendMessage(text: String) {
        if (text.isBlank()) return
        // Push the message through the WebSocket
        webSocketClient?.sendMessage(text)
    }

    override fun onCleared() {
        super.onCleared()
        webSocketClient?.disconnect()
    }

    // Factory so each group gets a unique ViewModel instance
    class Factory(
        private val groupId: String,
        private val repository: CampusHubRepository
    ) : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T =
            ChatViewModel(groupId, repository) as T
    }
}