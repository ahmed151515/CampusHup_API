export interface ChatGroup {
  id: number | string;
  course_code: string;
  course_name: string;
}

export interface ChatMessage {
  id: number | string;
  content: string;
  sender: {
    id?: number;
    college_id: string;
    full_name: string;
  };
  created_at: string;
}

export interface ConversationFeedView {
  messages: ChatMessage[];
  is_loading_history: boolean;
  is_connecting_live: boolean;
  has_more_history: boolean;
  send_status: 'idle' | 'sending' | 'error';
  connection_error: string | null;
}
