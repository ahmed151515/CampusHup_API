package com.example.campus.RegisterSubjects.ui.registered

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.async
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import com.example.campus.RegisterSubjects.model.Semester
import com.example.campus.RegisterSubjects.model.Subject
import com.example.campus.RegisterSubjects.model.SubjectStatus
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result

class RegisteredSubjectsViewModel(
    private val repository: CampusHubRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(RegisteredSubjectsUiState())
    val uiState: StateFlow<RegisteredSubjectsUiState> = _uiState

    init {
        loadSemester(Semester.FIRST)
    }

    fun loadSemester(semester: Semester) {
        viewModelScope.launch {
            // Fetch profile and enrollments concurrently
            val profileDeferred = async { repository.getMyProfile() }
            val enrollmentsDeferred = async { repository.getMyEnrollments() }

            val profileResult = profileDeferred.await()
            val enrollmentsResult = enrollmentsDeferred.await()

            if (profileResult !is Result.Success || enrollmentsResult !is Result.Success) return@launch

            val deptCode = profileResult.data.department ?: ""
            // Only active enrollments
            val activeCodes = enrollmentsResult.data
                .filter { it.status == "active" }
                .map { it.course.lowercase() }
                .toSet()

            if (activeCodes.isEmpty()) {
                _uiState.value = RegisteredSubjectsUiState(semester = semester, subjects = emptyList())
                return@launch
            }

            val allCoursesResult = repository.getDepartmentCourses(deptCode)
            if (allCoursesResult !is Result.Success) return@launch

            val subjects = allCoursesResult.data
                .filter { activeCodes.contains(it.code.lowercase()) }
                .map { course ->
                    Subject(
                        id = course.code.hashCode(),
                        name = course.name,
                        code = course.code,
                        creditHours = course.creditHours ?: 3,
                        status = SubjectStatus.SELECTED,
                        semester = semester,
                        isSelected = true
                    )
                }

            _uiState.value = RegisteredSubjectsUiState(
                semester = semester,
                subjects = subjects
            )
        }
    }

    fun refresh() {
        loadSemester(_uiState.value.semester)
    }

    class Factory(private val repository: CampusHubRepository) : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T =
            RegisteredSubjectsViewModel(repository) as T
    }
}