package com.example.campus.announcement.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import com.example.campus.core.model.Announcement
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

sealed class AnnouncementsState {
    object Loading : AnnouncementsState()
    data class Success(val announcements: List<Announcement>) : AnnouncementsState()
    data class Error(val message: String) : AnnouncementsState()
}

class AnnouncementsViewModel(
    private val repository: CampusHubRepository,
    private val courseCode: String
) : ViewModel() {

    private val _state = MutableStateFlow<AnnouncementsState>(AnnouncementsState.Loading)
    val state: StateFlow<AnnouncementsState> = _state

    init {
        loadAnnouncements()
    }

    fun loadAnnouncements() {
        viewModelScope.launch {
            _state.value = AnnouncementsState.Loading
            when (val result = repository.getAnnouncements(courseCode)) {
                is Result.Success -> _state.value = AnnouncementsState.Success(result.data)
                is Result.Error   -> _state.value = AnnouncementsState.Error(result.message)
            }
        }
    }

    class Factory(
        private val repository: CampusHubRepository,
        private val courseCode: String
    ) : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T =
            AnnouncementsViewModel(repository, courseCode) as T
    }
}
