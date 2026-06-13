package com.example.campus.book.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import com.example.campus.core.model.Material
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

sealed class BooksState {
    object Loading : BooksState()
    data class Success(val materials: List<Material>) : BooksState()
    data class Error(val message: String) : BooksState()
}

class BooksViewModel(
    private val repository: CampusHubRepository,
    private val courseCode: String
) : ViewModel() {

    private val _state = MutableStateFlow<BooksState>(BooksState.Loading)
    val state: StateFlow<BooksState> = _state

    init {
        loadMaterials()
    }

    fun loadMaterials() {
        viewModelScope.launch {
            _state.value = BooksState.Loading
            when (val result = repository.getMaterials(courseCode)) {
                is Result.Success -> _state.value = BooksState.Success(result.data)
                is Result.Error   -> _state.value = BooksState.Error(result.message)
            }
        }
    }

    class Factory(
        private val repository: CampusHubRepository,
        private val courseCode: String
    ) : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T =
            BooksViewModel(repository, courseCode) as T
    }
}
