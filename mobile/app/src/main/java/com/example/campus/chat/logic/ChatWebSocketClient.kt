package com.example.campus.chat.logic

import android.util.Log
import com.example.campus.chat.model.Message
import com.google.gson.Gson
import com.google.gson.annotations.SerializedName
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.SharedFlow
import okhttp3.*
import okio.ByteString

// Payload for sending a message over WebSocket
data class SendMessagePayload(
    @SerializedName("content") val content: String
)

// API format for incoming WebSocket messages
data class ApiChatSender(
    @SerializedName("college_id") val collegeId: String,
    @SerializedName("full_name")  val fullName: String
)

data class ApiWebSocketMessage(
    @SerializedName("id")         val id: Int,
    @SerializedName("sender")     val sender: ApiChatSender,
    @SerializedName("content")    val content: String,
    @SerializedName("created_at") val createdAt: String
)

class ChatWebSocketClient(
    private val client: OkHttpClient,
    private val courseCode: String,
    private val token: String
) {
    private val _incomingMessages = MutableSharedFlow<Message>(extraBufferCapacity = 100)
    val incomingMessages: SharedFlow<Message> = _incomingMessages

    private var webSocket: WebSocket? = null
    private val gson = Gson()

    fun connect() {
        if (webSocket != null) return

        // Use wss protocol for secure websockets
        val wsUrl = "wss://campus-hup-api--ahmedarafa20044.replit.app/ws/chat/$courseCode/?token=$token"
        
        val request = Request.Builder()
            .url(wsUrl)
            .build()

        webSocket = client.newWebSocket(request, object : WebSocketListener() {
            override fun onOpen(webSocket: WebSocket, response: Response) {
                Log.d("ChatWS", "WebSocket connected: $wsUrl")
            }

            override fun onMessage(webSocket: WebSocket, text: String) {
                Log.d("ChatWS", "Message received: $text")
                try {
                    val apiMsg = gson.fromJson(text, ApiWebSocketMessage::class.java)
                    val time = try {
                        apiMsg.createdAt.substringAfter("T").take(5)
                    } catch (_: Exception) { "" }
                    
                    val uiMessage = Message(
                        id = apiMsg.id.toString(),
                        senderId = apiMsg.sender.collegeId,
                        senderName = apiMsg.sender.fullName,
                        text = apiMsg.content,
                        time = time
                    )
                    _incomingMessages.tryEmit(uiMessage)
                } catch (e: Exception) {
                    Log.e("ChatWS", "Failed to parse message", e)
                }
            }

            override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
                Log.e("ChatWS", "WebSocket failure", t)
                this@ChatWebSocketClient.webSocket = null
                // Could implement reconnection logic here
            }

            override fun onClosed(webSocket: WebSocket, code: Int, reason: String) {
                Log.d("ChatWS", "WebSocket closed: $reason")
                this@ChatWebSocketClient.webSocket = null
            }
        })
    }

    fun sendMessage(text: String) {
        val payload = SendMessagePayload(content = text)
        val json = gson.toJson(payload)
        Log.d("ChatWS", "Sending message: $json")
        webSocket?.send(json)
    }

    fun disconnect() {
        webSocket?.close(1000, "User left chat")
        webSocket = null
    }
}
