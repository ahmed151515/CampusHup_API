package com.example.campus.chat.model

data class Message(
    val id: String = java.util.UUID.randomUUID().toString(),
    val senderName: String = "",
    val senderId: String,           // "me" for own messages
    val studentId: String = "",
    val text: String,
    val time: String
)
