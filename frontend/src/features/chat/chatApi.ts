import { apiClient } from '@/lib/apiClient';
import type { ChatGroup, ChatMessage } from './types';

export async function fetchChatGroups(): Promise<ChatGroup[]> {
  const response = await apiClient.get<ChatGroup[]>('/api/v1/chat/', {
    headers: { 'X-Skip-Error-Route': 'true' },
  });
  return response.data;
}

export async function fetchChatHistory(courseCode: string): Promise<ChatMessage[]> {
  const response = await apiClient.get<{ results: ChatMessage[] }>(
    `/api/v1/chat/${courseCode}/messages/`,
    {
      headers: { 'X-Skip-Error-Route': 'true' },
    }
  );
  return [...(response.data.results || [])].reverse();
}
