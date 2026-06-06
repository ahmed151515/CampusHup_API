package com.example.campus.RegisterSubjects.model

enum class SubjectStatus {
    SELECTED,
    OPTIONAL,
    MANDATORY,
    LOCKED
}

enum class Semester {
    FIRST,
    SECOND,
    SUMMER
}

data class Subject(
    val id: Int,
    val name: String,
    val code: String,
    val creditHours: Int,
    val status: SubjectStatus,
    val semester: Semester,
    var isSelected: Boolean = false
)