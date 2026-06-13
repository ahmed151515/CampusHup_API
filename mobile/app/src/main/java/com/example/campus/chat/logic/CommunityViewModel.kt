package com.example.campus.chat.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import com.example.campus.core.model.ChatGroup
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

sealed class CommunityState {
    object Loading : CommunityState()
    data class Success(val groups: List<ChatGroup>) : CommunityState()
    data class Error(val message: String) : CommunityState()
}

class CommunityViewModel(
    private val repository: CampusHubRepository
) : ViewModel() {

    private val _state = MutableStateFlow<CommunityState>(CommunityState.Loading)
    val state: StateFlow<CommunityState> = _state

    init {
        loadGroups()
    }

    fun loadGroups() {
        viewModelScope.launch {
            _state.value = CommunityState.Loading
            when (val result = repository.getChatGroups()) {
                is Result.Success -> _state.value = CommunityState.Success(result.data)
                is Result.Error   -> _state.value = CommunityState.Error(result.message)
            }
        }
    }

    class Factory(
        private val repository: CampusHubRepository
    ) : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T =
            CommunityViewModel(repository) as T
    }
}
