import { useEffect, useState, useRef, useCallback } from 'react';
import { getAccessToken } from '@/lib/authStorage';
import { WS_BASE_URL } from '@/config/env';
import { fetchChatHistory } from './chatApi';
import type { ChatMessage } from './types';

export function useChatConversation(courseCode: string) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoadingHistory, setIsLoadingHistory] = useState(true);
  const [isConnectingLive, setIsConnectingLive] = useState(true);
  const [sendStatus, setSendStatus] = useState<'idle' | 'sending' | 'error'>('idle');
  const [connectionError, setConnectionError] = useState<string | null>(null);
  const [isServerError, setIsServerError] = useState(false);

  const socketRef = useRef<WebSocket | null>(null);

  const loadHistory = useCallback(async () => {
    setIsLoadingHistory(true);
    setConnectionError(null);
    setIsServerError(false);
    try {
      const history = await fetchChatHistory(courseCode);
      setMessages(history);
    } catch (err: any) {
      console.error('Failed to load chat history:', err);
      if (err.response?.status >= 500) {
        setIsServerError(true);
      } else {
        setConnectionError('Failed to load chat history.');
      }
    } finally {
      setIsLoadingHistory(false);
    }
  }, [courseCode]);

  useEffect(() => {
    loadHistory();

    const token = getAccessToken();
    if (!token) {
      setConnectionError('Authentication failed: no access token found.');
      setIsConnectingLive(false);
      return;
    }

    setIsConnectingLive(true);
    const wsUrl = `${WS_BASE_URL}/ws/chat/${courseCode}/?token=${token}`;
    const ws = new WebSocket(wsUrl);
    socketRef.current = ws;

    ws.onopen = () => {
      console.log('WebSocket connected to course:', courseCode);
      setIsConnectingLive(false);
      setConnectionError(null);
    };

    ws.onmessage = (event) => {
      try {
        const parsed = JSON.parse(event.data);
        if (parsed.error) {
          console.error('WebSocket server error:', parsed.error);
          setSendStatus('error');
          return;
        }
        setMessages((prev) => {
          if (prev.some((m) => m.id === parsed.id)) {
            return prev;
          }
          return [...prev, parsed];
        });
      } catch (err) {
        console.error('Failed to parse WebSocket message:', err);
      }
    };

    ws.onclose = (event) => {
      console.log('WebSocket closed with code:', event.code);
      setIsConnectingLive(false);
      if (event.code === 4001) {
        setConnectionError('Authentication failed: please log in again.');
      } else if (event.code === 4003) {
        setConnectionError('You do not have access to this chat.');
      } else if (event.code === 4004) {
        setConnectionError('Chat room not found.');
      } else if (event.code !== 1000 && event.code !== 1001) {
        setConnectionError('Lost connection to chat server.');
      }
    };

    ws.onerror = (err) => {
      console.error('WebSocket error:', err);
      setConnectionError('Failed to connect to chat server.');
    };

    return () => {
      ws.close();
      socketRef.current = null;
    };
  }, [courseCode, loadHistory]);

  const sendMessage = useCallback((content: string) => {
    if (!socketRef.current || socketRef.current.readyState !== WebSocket.OPEN) {
      setSendStatus('error');
      console.error('Cannot send message: WebSocket is not open.');
      return;
    }

    setSendStatus('sending');
    try {
      socketRef.current.send(JSON.stringify({ content }));
      setSendStatus('idle');
    } catch (err) {
      console.error('Failed to send message:', err);
      setSendStatus('error');
    }
  }, []);

  return {
    messages,
    is_loading_history: isLoadingHistory,
    is_connecting_live: isConnectingLive,
    has_more_history: false,
    send_status: sendStatus,
    connection_error: connectionError,
    is_server_error: isServerError,
    retry: loadHistory,
    sendMessage,
  };
}
