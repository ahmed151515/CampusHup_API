package com.example.campus.RegisterSubjects.ui.registration


import androidx.lifecycle.ViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import com.example.campus.RegisterSubjects.model.Semester
import com.example.campus.RegisterSubjects.model.Subject
import com.example.campus.RegisterSubjects.model.SubjectRepository
import com.example.campus.RegisterSubjects.model.SubjectStatus

class SubjectRegistrationViewModel : ViewModel() {

    private val _uiState = MutableStateFlow(
        SubjectRegistrationUiState()
    )

    val uiState: StateFlow<SubjectRegistrationUiState>
            = _uiState

    fun initialize(
        semester: Semester
    ) {
        loadSemester(semester)
    }

    fun loadSemester(
        semester: Semester
    ) {

        val subjects =
            SubjectRepository
                .getSubjectsForSemester(semester)

        val selected =
            subjects.filter { it.isSelected }

        _uiState.value =
            SubjectRegistrationUiState(
                semester = semester,
                subjects = subjects,
                selectedCount = selected.size,
                totalCredits =
                selected.sumOf {
                    it.creditHours
                }
            )
    }

    fun toggleSubject(
        subject: Subject
    ) {

        if (
            subject.status ==
            SubjectStatus.LOCKED
        ) {
            return
        }

        subject.isSelected =
            !subject.isSelected

        refresh()
    }

    fun clearSelection() {

        SubjectRepository
            .getSubjectsForSemester(
                _uiState.value.semester
            )
            .forEach {
                it.isSelected = false
            }

        refresh()
    }

    private fun refresh() {

        val semester =
            _uiState.value.semester

        val subjects =
            SubjectRepository
                .getSubjectsForSemester(
                    semester
                )

        val selected =
            subjects.filter {
                it.isSelected
            }

        _uiState.update {

            it.copy(
                subjects = subjects.toList(),
                selectedCount =
                selected.size,
                totalCredits =
                selected.sumOf {
                    it.creditHours
                }
            )
        }
    }
}