package com.example.campus.RegisterSubjects.ui.registered


import com.example.campus.RegisterSubjects.model.Semester
import com.example.campus.RegisterSubjects.model.Subject

data class RegisteredSubjectsUiState(
    val semester: Semester = Semester.FIRST,
    val subjects: List<Subject> = emptyList()
)