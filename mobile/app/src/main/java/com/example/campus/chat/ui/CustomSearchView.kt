package com.example.campus.chat.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextField
import androidx.compose.material3.TextFieldDefaults
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

@Composable
fun CustomSearchView(
    search: String,
    modifier: Modifier = Modifier,
    onValueChange: (String) -> Unit
) {
    Box(
        modifier = modifier
            .padding(10.dp)
            .clip(CircleShape)
            // Using surfaceVariant from the theme for the background
            .background(MaterialTheme.colorScheme.surfaceVariant)
    ) {
        TextField(
            value = search,
            onValueChange = onValueChange,
            colors = TextFieldDefaults.colors(
                // Text Colors adapt to dark/light mode
                focusedTextColor = MaterialTheme.colorScheme.onSurface,
                unfocusedTextColor = MaterialTheme.colorScheme.onSurface,

                // Let the Box handle the background color and shape
                focusedContainerColor = Color.Transparent,
                unfocusedContainerColor = Color.Transparent,

                // Placeholder Colors[cite: 2]
                focusedPlaceholderColor = MaterialTheme.colorScheme.onSurfaceVariant,
                unfocusedPlaceholderColor = MaterialTheme.colorScheme.onSurfaceVariant,

                // Icon Colors[cite: 2]
                focusedLeadingIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
                unfocusedLeadingIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
                focusedTrailingIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
                unfocusedTrailingIconColor = MaterialTheme.colorScheme.onSurfaceVariant,

                // Indicator (Underline) Colors
                focusedIndicatorColor = Color.Transparent,
                unfocusedIndicatorColor = Color.Transparent,

                // Cursor matches the primary theme color[cite: 2]
                cursorColor = MaterialTheme.colorScheme.primary
            ),
            leadingIcon = { Icon(imageVector = Icons.Default.Search, contentDescription = "Search") },
//            trailingIcon = { Icon(imageVector = Icons.Default.Search, contentDescription = "Search") },
            placeholder = { Text(text = "Search") }
        )
    }
}