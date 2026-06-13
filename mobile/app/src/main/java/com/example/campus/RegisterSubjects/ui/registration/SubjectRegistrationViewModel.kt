package com.example.campus.RegisterSubjects.ui.registration

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import com.example.campus.RegisterSubjects.model.Semester
import com.example.campus.RegisterSubjects.model.Subject
import com.example.campus.RegisterSubjects.model.SubjectStatus
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll

class SubjectRegistrationViewModel(
    private val repository: CampusHubRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(SubjectRegistrationUiState())
    val uiState: StateFlow<SubjectRegistrationUiState> = _uiState

    fun initialize(semester: Semester) {
        loadSemester(semester)
    }

    fun loadSemester(semester: Semester) {
        viewModelScope.launch {
            val profileDeferred = async { repository.getMyProfile() }
            val eligibleDeferred = async { repository.getEligibleCourses() }
            
            val profileResult = profileDeferred.await()
            val eligibleResult = eligibleDeferred.await()
            
            if (profileResult is Result.Success) {
                val deptCode = profileResult.data.department ?: ""
                val coursesResult = repository.getDepartmentCourses(deptCode)
                
                if (coursesResult is Result.Success) {
                    val courseList = coursesResult.data
                    val eligibleCodes = if (eligibleResult is Result.Success) {
                        eligibleResult.data.map { it.lowercase() }
                    } else emptyList()
                
                    val subjects = courseList.map { course ->
                        val isEligible = eligibleCodes.contains(course.code.lowercase())
                        val status = if (isEligible) SubjectStatus.OPTIONAL else SubjectStatus.LOCKED
                        
                        Subject(
                            id = course.code.hashCode(),
                            name = course.name,
                            code = course.code,
                            creditHours = course.creditHours ?: 3,
                            status = status,
                            semester = semester,
                            isSelected = false
                        )
                    }.toMutableList()
                    
                    _uiState.value = SubjectRegistrationUiState(
                        semester = semester,
                        subjects = subjects,
                        selectedCount = 0,
                        totalCredits = 0
                    )
                }
            }
        }
    }

    fun toggleSubject(subject: Subject) {
        if (subject.status == SubjectStatus.LOCKED) {
            return
        }

        val currentSubjects = _uiState.value.subjects.toMutableList()
        val index = currentSubjects.indexOfFirst { it.id == subject.id }
        if (index != -1) {
            currentSubjects[index] = currentSubjects[index].copy(isSelected = !subject.isSelected)
        }

        refresh(currentSubjects)
    }

    fun clearSelection() {
        val currentSubjects = _uiState.value.subjects.map { it.copy(isSelected = false) }
        refresh(currentSubjects)
    }

    private fun refresh(subjects: List<Subject>) {
        val selected = subjects.filter { it.isSelected }
        _uiState.update {
            it.copy(
                subjects = subjects,
                selectedCount = selected.size,
                totalCredits = selected.sumOf { s -> s.creditHours }
            )
        }
    }

    suspend fun submitRegistration(): Pair<Boolean, String> {
        val studentId = repository.getMyCollegeId() ?: return Pair(false, "Could not get college ID")
        val selectedSubjects = _uiState.value.subjects.filter { it.isSelected }
        
        if (selectedSubjects.isEmpty()) {
            return Pair(false, "No subjects selected")
        }

        var successCount = 0
        var failMessages = mutableListOf<String>()

        for (subject in selectedSubjects) {
            val result = repository.enrollInCourse(subject.code, studentId)
            when (result) {
                is Result.Success -> successCount++
                is Result.Error -> failMessages.add("${subject.code}: ${result.message}")
            }
        }

        return if (failMessages.isEmpty()) {
            Pair(true, "Successfully enrolled in $successCount subject(s)")
        } else if (successCount > 0) {
            Pair(true, "Enrolled in $successCount subject(s). Some failed: ${failMessages.joinToString()}")
        } else {
            Pair(false, "Enrollment failed: ${failMessages.joinToString()}")
        }
    }

    class Factory(private val repository: CampusHubRepository) : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T =
            SubjectRegistrationViewModel(repository) as T
    }
}