package com.example.campus.assignment.logic

import android.content.Context
import android.net.Uri
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.example.campus.account.model.repository.CampusHubRepository
import com.example.campus.account.model.repository.Result
import com.example.campus.core.model.Assignment
import com.example.campus.core.model.Submission
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import java.io.File

sealed class AssignmentsState {
    object Loading : AssignmentsState()
    data class Success(val assignments: List<Assignment>) : AssignmentsState()
    data class Error(val message: String) : AssignmentsState()
}

sealed class SubmitState {
    object Idle : SubmitState()
    object Loading : SubmitState()
    data class Success(val submission: Submission) : SubmitState()
    data class Error(val message: String) : SubmitState()
}

class AssignmentsViewModel(
    private val repository: CampusHubRepository,
    private val courseCode: String
) : ViewModel() {

    private val _state = MutableStateFlow<AssignmentsState>(AssignmentsState.Loading)
    val state: StateFlow<AssignmentsState> = _state

    private val _submitState = MutableStateFlow<SubmitState>(SubmitState.Idle)
    val submitState: StateFlow<SubmitState> = _submitState

    init {
        loadAssignments()
    }

    fun loadAssignments() {
        viewModelScope.launch {
            _state.value = AssignmentsState.Loading
            when (val result = repository.getAssignments(courseCode)) {
                is Result.Success -> _state.value = AssignmentsState.Success(result.data)
                is Result.Error   -> _state.value = AssignmentsState.Error(result.message)
            }
        }
    }

    fun submitAssignment(context: Context, assignmentId: Int, fileUri: Uri) {
        viewModelScope.launch {
            _submitState.value = SubmitState.Loading
            try {
                // Resolve the Uri to a temporary file for multipart upload
                val inputStream = context.contentResolver.openInputStream(fileUri) ?: run {
                    _submitState.value = SubmitState.Error("Could not open file")
                    return@launch
                }
                val tempFile = File(context.cacheDir, "assignment_upload_${System.currentTimeMillis()}.pdf")
                tempFile.outputStream().use { out -> inputStream.copyTo(out) }

                val requestFile = tempFile.asRequestBody("application/pdf".toMediaTypeOrNull())
                val filePart = MultipartBody.Part.createFormData("file", tempFile.name, requestFile)

                when (val result = repository.submitAssignment(courseCode, assignmentId, filePart)) {
                    is Result.Success -> {
                        tempFile.delete()
                        _submitState.value = SubmitState.Success(result.data)
                    }
                    is Result.Error -> {
                        tempFile.delete()
                        _submitState.value = SubmitState.Error(result.message)
                    }
                }
            } catch (e: Exception) {
                _submitState.value = SubmitState.Error("Upload failed: ${e.message}")
            }
        }
    }

    fun resetSubmitState() {
        _submitState.value = SubmitState.Idle
    }

    class Factory(
        private val repository: CampusHubRepository,
        private val courseCode: String
    ) : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T =
            AssignmentsViewModel(repository, courseCode) as T
    }
}
