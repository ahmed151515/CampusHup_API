package com.example.campus.attendance.ui

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import com.example.campus.core.model.Course
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class SubjectAttendance(
    val course: Course,
    val attendanceCount: Int,
    val inputCode: String = ""
)

data class AttendanceUiState(
    val isLoading: Boolean = false,
    val error: String? = null,
    val subjects: List<SubjectAttendance> = emptyList()
)

class AttendanceViewModel(
    private val repository: CampusHubRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(AttendanceUiState())
    val uiState: StateFlow<AttendanceUiState> = _uiState

    init {
        loadAttendance()
    }

    fun loadAttendance() {
        _uiState.update { it.copy(isLoading = true, error = null) }
        
        viewModelScope.launch {
            val profileDeferred = async { repository.getMyProfile() }
            val enrollmentsDeferred = async { repository.getMyEnrollments() }

            val profileResult = profileDeferred.await()
            val enrollmentsResult = enrollmentsDeferred.await()

            if (profileResult !is Result.Success) {
                _uiState.update { it.copy(isLoading = false, error = "Could not load profile") }
                return@launch
            }
            if (enrollmentsResult !is Result.Success) {
                val errMsg = (enrollmentsResult as? Result.Error)?.message ?: "Could not load enrollments"
                _uiState.update { it.copy(isLoading = false, error = errMsg) }
                return@launch
            }

            val deptCode = profileResult.data.department ?: ""
            val activeCodes = enrollmentsResult.data
                .filter { it.status == "active" }
                .map { it.course.lowercase() }
                .toSet()

            if (activeCodes.isEmpty()) {
                _uiState.update { it.copy(isLoading = false, subjects = emptyList()) }
                return@launch
            }

            val allCoursesResult = repository.getDepartmentCourses(deptCode)
            if (allCoursesResult !is Result.Success) {
                _uiState.update { it.copy(isLoading = false, error = "Could not load courses") }
                return@launch
            }

            val enrolledCourses = allCoursesResult.data.filter {
                activeCodes.contains(it.code.lowercase())
            }

            // For each enrolled course, fetch attendance records
            val attendanceDeferred = enrolledCourses.map { course ->
                async {
                    val attendanceResult = repository.getMyAttendance(course.code)
                    val count = if (attendanceResult is Result.Success<*>) {
                        (attendanceResult.data as? List<*>)?.size ?: 0
                    } else 0
                    
                    SubjectAttendance(
                        course = course,
                        attendanceCount = count
                    )
                }
            }
            
            val subjectAttendances = attendanceDeferred.awaitAll()
            
            _uiState.update { 
                it.copy(
                    isLoading = false,
                    subjects = subjectAttendances
                ) 
            }
        }
    }

    fun updateInputCode(courseCode: String, newCode: String) {
        _uiState.update { state ->
            val updatedSubjects = state.subjects.map {
                if (it.course.code == courseCode) {
                    it.copy(inputCode = newCode)
                } else it
            }
            state.copy(subjects = updatedSubjects)
        }
    }

    fun submitAttendanceCode(courseCode: String, onResult: (Boolean, String) -> Unit) {
        val subject = _uiState.value.subjects.find { it.course.code == courseCode }
        if (subject == null || subject.inputCode.isBlank()) {
            onResult(false, "Please enter a valid code")
            return
        }
        
        viewModelScope.launch {
            val result = repository.markAttendance(courseCode, subject.inputCode)
            if (result is Result.Success<*>) {
                onResult(true, "Attendance marked successfully!")
                // Refresh to update count and clear code
                loadAttendance() 
            } else if (result is Result.Error) {
                onResult(false, result.message)
            }
        }
    }

    class Factory(private val repository: CampusHubRepository) : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T =
            AttendanceViewModel(repository) as T
    }
}
