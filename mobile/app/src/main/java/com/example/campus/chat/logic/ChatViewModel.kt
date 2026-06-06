package com.example.campus.chat.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import com.example.campus.chat.model.Message
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import java.text.SimpleDateFormat
import java.util.*

// Per-group ViewModel — each groupId gets its own message list
class ChatViewModel(private val groupId: String) : ViewModel() {

    private val _messages = MutableStateFlow(seedMessages(groupId))
    val messages = _messages.asStateFlow()

    fun sendMessage(text: String) {
        if (text.isBlank()) return
        val time = SimpleDateFormat("HH:mm", Locale.getDefault()).format(Date())
        _messages.value = _messages.value + Message(
            senderId = "me",
            senderName = "Me",
            text = text,
            time = time
        )
    }

    // Factory so each group gets a unique ViewModel instance
    class Factory(private val groupId: String) : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T =
            ChatViewModel(groupId) as T
    }
}

// Seed some demo messages per group so each chat feels distinct
private fun seedMessages(groupId: String): List<Message> = when (groupId) {
    "1" -> listOf(
        Message(senderId = "prof", senderName = "Dr. Hassan", text = "Welcome to Image Processing group!", time = "09:00"),
        Message(senderId = "ali",   senderName = "Ali",        text = "Thank you Dr. Hassan 🙏",           time = "09:02"),
        Message(senderId = "sara",  senderName = "Sara",       text = "Can you share the lecture notes?",  time = "09:05"),
    )
    "2" -> listOf(
        Message(senderId = "prof",  senderName = "Dr. Ahmed",  text = "Compiler exam is next Thursday.",   time = "10:00"),
        Message(senderId = "omar",  senderName = "Omar",       text = "Which chapters should we focus on?",time = "10:15"),
        Message(senderId = "prof",  senderName = "Dr. Ahmed",  text = "All chapters from 1 to 6.",         time = "10:18"),
    )
    "3" -> listOf(
        Message(senderId = "nour",  senderName = "Nour",       text = "Did anyone finish the assignment?", time = "08:30"),
        Message(senderId = "khaled",senderName = "Khaled",     text = "Almost done, just the last query.", time = "08:45"),
        Message(senderId = "nour",  senderName = "Nour",       text = "Check your ER diagram too!",        time = "08:50"),
    )
    else -> listOf(
        Message(senderId = "system", senderName = "System", text = "Welcome to the group chat!", time = "00:00"),
    )
}