package com.example.campus.course.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import com.example.campus.core.model.Course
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
            when (val result = repository.getCourses()) {
                is Result.Success -> _courseState.value = CourseState.Success(result.data)
                is Result.Error   -> _courseState.value = CourseState.Error(result.message)
            }
        }
    }
}