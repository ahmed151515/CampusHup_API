package com.example.campus.bookBackup.ui.components

import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

@Composable
fun ErrorView(
    error: Throwable?,
    onRetry: () -> Unit,
    onDismiss: () -> Unit
) {
    error?.let {
        AlertDialog(
            onDismissRequest = onDismiss,
            title = { Text("Error Loading PDF") },
            text = {
                Text(
                    text = it.message ?: "An unknown error occurred",
                    color = Color.DarkGray
                )
            },
            confirmButton = {
                Button(onClick = onRetry) {
                    Text("Retry")
                }
            },
            dismissButton = {
                TextButton(onClick = onDismiss) {
                    Text("Close")
                }
            }
        )
    }
}