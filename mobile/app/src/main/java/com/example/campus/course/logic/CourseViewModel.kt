package com.example.campus.course.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import com.example.campus.core.model.Course
import kotlinx.coroutines.async
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

sealed class CourseState {
    object Loading : CourseState()
    data class Success(val courses: List<Course>) : CourseState()
    data class Error(val message: String) : CourseState()
}

class CourseViewModel(
    private val repository: CampusHubRepository
) : ViewModel() {

    private val _courseState = MutableStateFlow<CourseState>(CourseState.Loading)
    val courseState: StateFlow<CourseState> = _courseState

    init {
        loadCourses()
    }

    fun loadCourses(forceRefresh: Boolean = false) {
        // If we already have data and not forcing refresh, do nothing
        if (!forceRefresh && _courseState.value is CourseState.Success) return

        viewModelScope.launch {
            _courseState.value = CourseState.Loading

            // Fetch profile and enrollments concurrently
            val profileDeferred = async { repository.getMyProfile() }
            val enrollmentsDeferred = async { repository.getMyEnrollments() }

            val profileResult = profileDeferred.await()
            val enrollmentsResult = enrollmentsDeferred.await()

            if (profileResult !is Result.Success) {
                _courseState.value = CourseState.Error("Could not load profile")
                return@launch
            }

            if (enrollmentsResult !is Result.Success) {
                _courseState.value = CourseState.Error("Could not load enrollments")
                return@launch
            }

            val deptCode = profileResult.data.department ?: ""
            val enrolledCourseCodes = enrollmentsResult.data
                .filter { it.status == "active" }
                .map { it.course.lowercase() }
                .toSet()

            if (enrolledCourseCodes.isEmpty()) {
                _courseState.value = CourseState.Success(emptyList())
                return@launch
            }

            // Fetch all dept courses, then filter to only enrolled ones
            val allCoursesResult = repository.getDepartmentCourses(deptCode)
            when (allCoursesResult) {
                is Result.Success -> {
                    val enrolledCourses = allCoursesResult.data.filter {
                        enrolledCourseCodes.contains(it.code.lowercase())
                    }
                    _courseState.value = CourseState.Success(enrolledCourses)
                }
                is Result.Error -> _courseState.value = CourseState.Error(allCoursesResult.message)
            }
        }
    }
}