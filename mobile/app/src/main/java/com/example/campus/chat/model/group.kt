package com.example.campus.chat.model

data class GroupModel(
    val id: String,
    val groupImage: String,
    val groupName: String,
    var lastMessage: String,
    var lastMessageTime: String
)
