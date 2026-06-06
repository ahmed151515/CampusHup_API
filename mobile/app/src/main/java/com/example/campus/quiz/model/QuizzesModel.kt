package com.example.campus.quiz.model

data class Quiz(
    val id: Int,
    val name: String,
    val status: String
)

data class Question(
    val id: Int,
    val question: String,
    val options: List<String>
)

data class Result(
    val score: Int,
    val total: Int
)