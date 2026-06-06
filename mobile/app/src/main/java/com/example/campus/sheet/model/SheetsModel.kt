package com.example.campus.sheet.model

data class Sheet(
    val id: String,
    val title: String,
    val isSubmitted: Boolean,
    val content: String = ""
)