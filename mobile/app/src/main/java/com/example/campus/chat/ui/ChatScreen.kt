package com.example.campus.chat.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.campus.chat.logic.ChatViewModel
import com.example.campus.chat.ui.components.ChatInputBar
import com.example.campus.chat.ui.components.ChatTopBar
import com.example.campus.chat.ui.components.ReceivedMessageItem
import com.example.campus.chat.ui.components.SentMessageItem
import kotlinx.coroutines.launch

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ChatScreen(
    groupId: String,
    groupName: String,
    onBack: () -> Unit = {}
) {
    // Each group gets its own ViewModel keyed by groupId
    val viewModel: ChatViewModel = viewModel(
        key = "chat_$groupId",
        factory = ChatViewModel.Factory(groupId)
    )

    val messages by viewModel.messages.collectAsState()
    var inputText by remember { mutableStateOf("") }
    val listState = rememberLazyListState()
    val coroutineScope = rememberCoroutineScope()

    // Auto-scroll to the latest message
    LaunchedEffect(messages.size) {
        if (messages.isNotEmpty())
            listState.animateScrollToItem(messages.size - 1)
    }

    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        topBar = {
            ChatTopBar(
                groupName = groupName,
                onBack = onBack
            )
        },
        bottomBar = {
            ChatInputBar(
                value = inputText,
                onValueChange = { inputText = it },
                onSend = {
                    viewModel.sendMessage(inputText.trim())
                    inputText = ""
                    coroutineScope.launch {
                        if (messages.isNotEmpty())
                            listState.animateScrollToItem(messages.size - 1)
                    }
                }
            )
        }
    ) { paddingValues ->
        LazyColumn(
            state = listState,
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
                .padding(horizontal = 8.dp, vertical = 4.dp),
            verticalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            items(messages, key = { it.id }) { message ->
                if (message.senderId == "me") {
                    SentMessageItem(message = message)
                } else {
                    ReceivedMessageItem(message = message)
                }
            }
        }
    }
}