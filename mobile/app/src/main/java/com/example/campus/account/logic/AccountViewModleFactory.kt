package com.example.campus.account.logic

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import com.example.campus.account.model.repository.CampusHubRepository

class AccountViewModelFactory(
    private val repository: CampusHubRepository
) : ViewModelProvider.Factory {

    override fun <T : ViewModel> create(modelClass: Class<T>): T {
        if (modelClass.isAssignableFrom(AccountViewModel::class.java)) {
            @Suppress("UNCHECKED_CAST")
            return AccountViewModel(repository) as T
        }
        throw IllegalArgumentException("Unknown ViewModel class")
    }
}