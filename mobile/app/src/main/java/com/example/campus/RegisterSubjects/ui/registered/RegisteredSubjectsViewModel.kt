package com.example.campus.RegisterSubjects.ui.registered


import androidx.lifecycle.ViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import com.example.campus.RegisterSubjects.model.Semester
import com.example.campus.RegisterSubjects.model.SubjectRepository

class RegisteredSubjectsViewModel : ViewModel() {

    private val _uiState =
        MutableStateFlow(
            RegisteredSubjectsUiState()
        )

    val uiState:
            StateFlow<RegisteredSubjectsUiState>
            = _uiState

    init {
        loadSemester(
            Semester.FIRST
        )
    }

    fun loadSemester(
        semester: Semester
    ) {

        _uiState.value =
            RegisteredSubjectsUiState(
                semester = semester,
                subjects =
                SubjectRepository
                    .getRegisteredSubjectsForSemester(
                        semester
                    )
            )
    }

    fun refresh() {

        val semester =
            _uiState.value.semester

        _uiState.update {

            it.copy(
                subjects =
                SubjectRepository
                    .getRegisteredSubjectsForSemester(
                        semester
                    )
            )
        }
    }
}