package com.example.campus.RegisterSubjects.ui.registration


import com.example.campus.RegisterSubjects.model.Semester
import com.example.campus.RegisterSubjects.model.Subject

data class SubjectRegistrationUiState(
    val semester: Semester = Semester.FIRST,
    val subjects: List<Subject> = emptyList(),
    val selectedCount: Int = 0,
    val totalCredits: Int = 0
)