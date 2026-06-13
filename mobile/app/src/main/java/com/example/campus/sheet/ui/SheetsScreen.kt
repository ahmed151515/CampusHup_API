package com.example.campus.sheet.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Schedule
import androidx.compose.material3.*
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.example.campus.sheet.logic.SheetsViewModel
import com.example.campus.chat.ui.CustomSearchView
import com.example.campus.ui.theme.Success
import com.example.campus.ui.theme.SuccessBg

@Composable
fun SheetsScreen(
    viewModel: SheetsViewModel,
    onSheetClick: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .padding(horizontal = 16.dp)
    ) {
        Spacer(modifier = Modifier.height(44.dp))

        Text(
            text = "Assignments",
            fontWeight = FontWeight.Bold,

//            style = MaterialTheme.typography.headlineLarge.copy(fontWeight = FontWeight.Bold),
            color = MaterialTheme.colorScheme.onBackground ,
            style = MaterialTheme.typography.headlineMedium,
        )

        Spacer(modifier = Modifier.height(20.dp))
        CustomSearchView(
            search = viewModel.searchQuery,
            modifier = Modifier.fillMaxWidth(),
            onValueChange = { viewModel.onSearchChange(it) }
        )
//        OutlinedTextField(
//            value = viewModel.searchQuery,
//            onValueChange = { viewModel.onSearchChange(it) },
//            placeholder = { Text("Search by Sheet Name or Course...") },
//            shape = RoundedCornerShape(16.dp),
//            modifier = Modifier.fillMaxWidth()
//        )

        Spacer(modifier = Modifier.height(16.dp))

        LazyColumn {
            items(viewModel.filteredSheets) { sheet ->
                Card(
                    shape = RoundedCornerShape(20.dp),
                    colors = CardDefaults.cardColors(
                        containerColor = MaterialTheme.colorScheme.surface
                    ),
                    elevation = CardDefaults.cardElevation(4.dp),
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 10.dp)
                        .clickable {
                            viewModel.selectSheet(sheet)
                            onSheetClick()
                        }
                ) {
                    Column(
                        modifier = Modifier.padding(horizontal = 16.dp, vertical = 20.dp)
                    ) {
                        Text(
                            text = "Assignment ${sheet.id}:",
                            style = MaterialTheme.typography.labelMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Spacer(modifier = Modifier.height(8.dp))
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text(
                                text = sheet.title,
                                style = MaterialTheme.typography.titleLarge.copy(fontWeight = FontWeight.Bold),
                                color = MaterialTheme.colorScheme.onSurface,
                                modifier = Modifier.weight(1f)
                            )
                            StatusChipWithIcon(sheet.isSubmitted)
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun StatusChipWithIcon(isSubmitted: Boolean) {
    val bg = if (isSubmitted) SuccessBg else MaterialTheme.colorScheme.surfaceVariant
    val text = if (isSubmitted) "Submitted" else "In Review"
    val textColor = if (isSubmitted) Success else MaterialTheme.colorScheme.onSurfaceVariant
    val icon = if (isSubmitted) Icons.Default.CheckCircle else Icons.Default.Schedule

    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .background(bg, RoundedCornerShape(50))
            .padding(horizontal = 10.dp, vertical = 6.dp)
    ) {
        Icon(
            imageVector = icon,
            contentDescription = null,
            tint = textColor,
            modifier = Modifier.size(16.dp)
        )
        Spacer(modifier = Modifier.width(4.dp))
        Text(text = text, color = textColor, style = MaterialTheme.typography.labelSmall)
    }
}