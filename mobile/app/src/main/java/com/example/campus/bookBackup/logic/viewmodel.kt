package com.example.campus.bookBackup.logic

import android.net.Uri
import androidx.lifecycle.ViewModel
import com.rajat.pdfviewer.PdfRendererView
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update

class BookReaderViewModel : ViewModel() {

    // UI State
    private val _uiState = MutableStateFlow(BookReaderUiState())
    val uiState: StateFlow<BookReaderUiState> = _uiState.asStateFlow()

    // PDF Status Callback
    val statusCallback = object : PdfRendererView.StatusCallBack {
        override fun onPdfLoadStart() {
            _uiState.update { it.copy(isLoading = true, error = null) }
        }

        override fun onPdfLoadProgress(progress: Int, downloadedBytes: Long, totalBytes: Long?) {
            _uiState.update { it.copy(loadingProgress = progress) }
        }

        override fun onPdfLoadSuccess(absolutePath: String) {
            _uiState.update { it.copy(isLoading = false) }
        }

        override fun onError(error: Throwable) {
            _uiState.update { it.copy(isLoading = false, error = error) }
        }

        override fun onPageChanged(currentPage: Int, totalPage: Int) {
            _uiState.update { it.copy(currentPage = currentPage, totalPages = totalPage) }
        }
    }

    // Zoom Listener
//    val zoomListener = object : PdfRendererView.ZoomListener {
//        override fun onZoomChanged(isZoomedIn: Boolean, scale: Float) {
//            _uiState.update { it.copy(isZoomedIn = isZoomedIn, currentScale = scale) }
//        }
//    }
//    fun zoomIn() {
//        _uiState.update { it.copy(currentScale = it.currentScale * 1.25f) }
//    }
//
//    fun zoomOut() {
//        _uiState.update { it.copy(currentScale = it.currentScale / 1.25f) }
//    }
    // PDF Source


    fun loadPdfFromLocal(uri: Uri) {
        _uiState.update { it.copy(pdfUrl = uri.toString()) }
    }

    // Navigation
    fun nextPage() {
        val current = _uiState.value.currentPage
        val total = _uiState.value.totalPages
        if (current < total) {
            _uiState.update { it.copy(currentPage = current + 1) }
        }
    }

    fun previousPage() {
        val current = _uiState.value.currentPage
        if (current > 1) {
            _uiState.update { it.copy(currentPage = current - 1) }
        }
    }
    fun goBack() {
        _uiState.update { it.copy(isNavigatingBack = true) }
    }

    fun resetNavigation() {
        _uiState.update { it.copy(isNavigatingBack = false) }
    }

//    // Bottom Navigation
//    fun selectBottomTab(tab: BottomTab) {
//        _uiState.update { it.copy(selectedBottomTab = tab) }
//    }
    fun loadPdfFromUrl(url: String) {
        _uiState.update { it.copy(pdfUrl = url) }
    }
    fun clearError() {
        _uiState.update { it.copy(error = null) }
    }
}

// PDF Source sealed class
//sealed class PdfSource {
//    data class Remote(val url: String) : PdfSource()
//    data class Local(val uri: Uri) : PdfSource()
//}

data class BookReaderUiState(
    val pdfUrl: String = "https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-intro.pdf",
    val isLoading: Boolean = false,
    val loadingProgress: Int = 0,
    val currentPage: Int = 1,
    val totalPages: Int = 0,
    val error: Throwable? = null,
    val isNavigatingBack: Boolean = false
)


enum class BottomTab {
    Home, Community, Books, Notification
}