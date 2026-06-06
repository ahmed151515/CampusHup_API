package com.example.campus.sheet.logic

import androidx.compose.runtime.*
import androidx.lifecycle.ViewModel
import com.example.campus.sheet.model.Sheet

class SheetsViewModel : ViewModel() {

    // Simulated backend data
    private val _sheets = mutableStateListOf(
        Sheet("1", "Introduction to Logic", true),
        Sheet("2", "Calculus II - Week 4", true),
        Sheet("3", "Modern History Essay", false),
        Sheet("4", "Eumination Cultures", false),
        Sheet("5", "Calculus / Evaluation", false)
    )

    var searchQuery by mutableStateOf("")
        private set

    var selectedSheet by mutableStateOf<Sheet?>(null)
        private set

    var fontSize by mutableStateOf(16f)
        private set

    var currentPage by mutableStateOf(1)
        private set

    val filteredSheets: List<Sheet>
        get() = _sheets.filter {
            it.title.contains(searchQuery, ignoreCase = true)
        }

    fun onSearchChange(query: String) {
        searchQuery = query
    }

    fun selectSheet(sheet: Sheet) {
        selectedSheet = sheet
        currentPage = 1
    }

    fun increaseFont() {
        fontSize += 2f
    }

    fun decreaseFont() {
        if (fontSize > 12) fontSize -= 2f
    }

    fun nextPage() {
        currentPage++
    }

    fun prevPage() {
        if (currentPage > 1) currentPage--
    }

    fun updateContent(newContent: String) {
        selectedSheet = selectedSheet?.copy(content = newContent)
    }
}