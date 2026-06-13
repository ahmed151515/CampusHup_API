package com.example.campus.chat.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.campus.chat.model.GroupModel

@Composable
fun CommunityScreen(
    groups: List<GroupModel>,
    onGroupClick: (GroupModel) -> Unit = {}
) {
    var searchQuery by rememberSaveable { mutableStateOf("") }

    val filteredGroups = if (searchQuery.isBlank()) groups
        else groups.filter { it.groupName.contains(searchQuery, ignoreCase = true) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 16.dp)
    ) {
        Spacer(modifier = Modifier.height(42.dp))

        Text(
            text = "Chats",
            fontWeight = FontWeight.Bold,
            style = MaterialTheme.typography.headlineMedium,
//            fontSize = 32.sp,
            color = MaterialTheme.colorScheme.onBackground,
            modifier = Modifier.padding(bottom = 12.dp)
        )

        CustomSearchView(
            search = searchQuery,
            modifier = Modifier.fillMaxWidth(),
            onValueChange = { searchQuery = it }
        )

//        OutlinedTextField(
//            value = searchQuery,
//            onValueChange = { searchQuery = it },
//            placeholder = { Text("Search groups...") },
//            leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
//            shape = RoundedCornerShape(16.dp),
//            modifier = Modifier.fillMaxWidth(),
//            singleLine = true
//        )

        Spacer(modifier = Modifier.height(12.dp))

        if (filteredGroups.isEmpty()) {
            Box(modifier = Modifier.weight(1f).fillMaxWidth(), contentAlignment = androidx.compose.ui.Alignment.Center) {
                Text(text = "No groups available", color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        } else {
            LazyColumn(modifier = Modifier.weight(1f)) {
                items(filteredGroups) { group ->
                    GroupCard(
                        groupModel = group,
                        onClick = { onGroupClick(group) }
                    )
                    HorizontalDivider(
                        thickness = 1.dp,
                        color = MaterialTheme.colorScheme.outlineVariant
                    )
                }
            }
        }
    }
}