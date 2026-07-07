import React, { useEffect, useState, useRef } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useChatConversation } from './useChatConversation';
import { fetchChatGroups } from './chatApi';
import { useAuth } from '@/app/providers/AuthProvider';
import { LoadingSpinner } from '@/components/LoadingSpinner';
import { ServerErrorPage } from '@/features/system-pages/ServerErrorPage';

export const ChatConversationPage: React.FC = () => {
  const { courseCode } = useParams<{ courseCode: string }>();
  const code = courseCode || '';

  const { user } = useAuth();
  const {
    messages,
    is_loading_history,
    connection_error,
    is_server_error,
    retry,
    sendMessage,
  } = useChatConversation(code);

  const [courseName, setCourseName] = useState<string>('');
  const [inputText, setInputText] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    async function loadCourseDetail() {
      try {
        const groups = await fetchChatGroups();
        const match = groups.find((g) => g.course_code.toLowerCase() === code.toLowerCase());
        if (match) {
          setCourseName(match.course_name);
        }
      } catch (err) {
        console.error('Failed to resolve course name:', err);
      }
    }
    if (code) {
      loadCourseDetail();
    }
  }, [code]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, is_loading_history]);

  const handleSend = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim()) return;
    sendMessage(inputText.trim());
    setInputText('');
  };

  const formatTime = (isoString: string) => {
    try {
      const date = new Date(isoString);
      return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    } catch (e) {
      return '';
    }
  };

  if (is_loading_history) {
    return (
      <div style={{ display: 'flex', minHeight: '80vh', alignItems: 'center', justifyContent: 'center' }}>
        <LoadingSpinner label="Loading chat history..." />
      </div>
    );
  }

  if (is_server_error) {
    return <ServerErrorPage onRetry={retry} />;
  }

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        height: 'calc(100vh - 64px)',
        maxWidth: '800px',
        margin: '0 auto',
        padding: '16px',
      }}
    >
      {/* Header */}
      <div
        className="card-container"
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '16px 20px',
          marginBottom: '16px',
          borderRadius: 'var(--rounded-lg)',
          boxShadow: '0 4px 12px rgba(0, 109, 119, 0.1)',
        }}
      >
        <div>
          <Link
            to="/chat"
            style={{
              textDecoration: 'none',
              color: 'var(--primary)',
              fontSize: '0.875rem',
              fontWeight: 600,
              display: 'flex',
              alignItems: 'center',
              gap: '4px',
              marginBottom: '4px',
            }}
          >
            <span>←</span> Back to Chats
          </Link>
          <h2 style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-primary)' }}>
            {courseName || code.toUpperCase()}
          </h2>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', textTransform: 'uppercase', fontWeight: 600 }}>
            {code}
          </span>
        </div>
        <Link
          to="/profile"
          style={{
            textDecoration: 'none',
            color: 'var(--primary)',
            fontSize: '0.875rem',
            fontWeight: 600,
            padding: '8px 16px',
            border: '1px solid var(--primary-light)',
            borderRadius: 'var(--rounded-md)',
            transition: 'background-color 0.2s',
          }}
          onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = 'var(--neutral-surface-variant)')}
          onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = 'transparent')}
        >
          My Profile
        </Link>
      </div>

      {/* Error Banner */}
      {connection_error ? (
        <div
          style={{
            backgroundColor: 'rgba(229, 115, 115, 0.1)',
            border: '1px solid var(--error)',
            color: 'var(--error)',
            padding: '12px 16px',
            borderRadius: 'var(--rounded-md)',
            fontSize: '0.875rem',
            marginBottom: '16px',
            textAlign: 'center',
            fontWeight: 500,
          }}
        >
          {connection_error}
        </div>
      ) : null}

      {/* Messages Feed */}
      <div
        className="card-container"
        style={{
          flex: 1,
          overflowY: 'auto',
          padding: '20px',
          display: 'flex',
          flexDirection: 'column',
          gap: '16px',
          backgroundColor: 'var(--neutral-bg)',
          borderRadius: 'var(--rounded-xl)',
          boxShadow: 'inset 0 2px 8px rgba(0,0,0,0.05)',
          marginBottom: '16px',
        }}
      >
        {messages.length === 0 ? (
          <div
            style={{
              display: 'flex',
              flex: 1,
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--text-secondary)',
              gap: '8px',
            }}
          >
            <span style={{ fontSize: '2rem' }}>💬</span>
            <p style={{ fontWeight: 500 }}>No messages yet</p>
            <p style={{ fontSize: '0.75rem' }}>Be the first to say hello!</p>
          </div>
        ) : (
          messages.map((msg) => {
            const isMe = user && msg.sender.college_id === user.college_id;
            return (
              <div
                key={msg.id}
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: isMe ? 'flex-end' : 'flex-start',
                  maxWidth: '75%',
                  alignSelf: isMe ? 'flex-end' : 'flex-start',
                }}
              >
                <span
                  style={{
                    fontSize: '0.75rem',
                    color: 'var(--text-secondary)',
                    marginBottom: '4px',
                    fontWeight: 600,
                  }}
                >
                  {msg.sender.full_name}
                </span>
                <div
                  style={{
                    padding: '12px 16px',
                    borderRadius: isMe ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
                    backgroundColor: isMe ? 'var(--primary)' : 'var(--neutral-surface)',
                    color: isMe ? '#FFFFFF' : 'var(--text-primary)',
                    boxShadow: '0 2px 6px rgba(0,0,0,0.05)',
                    lineHeight: 1.4,
                    fontSize: '0.875rem',
                    wordBreak: 'break-word',
                  }}
                >
                  {msg.content}
                </div>
                <span
                  style={{
                    fontSize: '0.7rem',
                    color: 'var(--text-secondary)',
                    marginTop: '4px',
                  }}
                >
                  {formatTime(msg.created_at)}
                </span>
              </div>
            );
          })
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Bar */}
      <form onSubmit={handleSend} style={{ display: 'flex', gap: '12px' }}>
        <input
          type="text"
          className="form-input"
          placeholder="Type a message..."
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          style={{ flex: 1 }}
        />
        <button type="submit" className="btn-primary" style={{ padding: '0 24px', flexShrink: 0 }}>
          Send
        </button>
      </form>
    </div>
  );
};
