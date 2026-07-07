import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { fetchChatGroups } from './chatApi';
import type { ChatGroup } from './types';
import { LoadingSpinner } from '@/components/LoadingSpinner';
import { ServerErrorPage } from '@/features/system-pages/ServerErrorPage';

export const ChatGroupsPage: React.FC = () => {
  const [groups, setGroups] = useState<ChatGroup[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isServerError, setIsServerError] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  const loadGroups = async () => {
    setIsLoading(true);
    setError(null);
    setIsServerError(false);
    try {
      const data = await fetchChatGroups();
      setGroups(data);
    } catch (err: any) {
      console.error(err);
      const status = err.response?.status;
      if (status >= 500) {
        setIsServerError(true);
      } else {
        setError('Failed to load chat groups. Please try again.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadGroups();
  }, []);

  if (isLoading) {
    return (
      <div style={{ display: 'flex', minHeight: '80vh', alignItems: 'center', justifyContent: 'center' }}>
        <LoadingSpinner label="Loading chats..." />
      </div>
    );
  }

  if (isServerError) {
    return <ServerErrorPage onRetry={loadGroups} />;
  }

  return (
    <div style={{ padding: '32px 24px', maxWidth: '1000px', margin: '0 auto' }}>
      <div style={{ marginBottom: '32px' }}>
        <h1
          style={{
            fontSize: '2rem',
            fontWeight: 700,
            color: 'var(--primary)',
            marginBottom: '8px',
            textWrap: 'balance',
          }}
        >
          My Course Chats
        </h1>
        <p style={{ color: 'var(--text-secondary)' }}>
          Collaborate with your professors and classmates
        </p>
      </div>

      {error ? (
        <div
          className="card-container"
          style={{
            textAlign: 'center',
            borderColor: 'var(--error)',
            padding: '24px',
          }}
        >
          <p style={{ color: 'var(--error)', marginBottom: '16px', fontWeight: 500 }}>{error}</p>
          <button className="btn-primary" onClick={loadGroups}>
            Retry
          </button>
        </div>
      ) : groups.length === 0 ? (
        <div
          className="card-container"
          style={{
            textAlign: 'center',
            padding: '48px 24px',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '16px',
          }}
        >
          <div
            style={{
              width: '64px',
              height: '64px',
              borderRadius: '50%',
              backgroundColor: 'rgba(0, 109, 119, 0.1)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--primary)',
              fontSize: '1.5rem',
              fontWeight: 700,
            }}
          >
            💬
          </div>
          <h2 style={{ fontSize: '1.25rem', fontWeight: 600, color: 'var(--text-primary)' }}>
            No Chats Available
          </h2>
          <p style={{ color: 'var(--text-secondary)', maxWidth: '400px', fontSize: '0.875rem', lineHeight: 1.5 }}>
            You are not currently enrolled or assigned to any active courses with chat channels.
          </p>
        </div>
      ) : (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))',
            gap: '20px',
          }}
        >
          {groups.map((group) => (
            <div
              key={group.id || group.course_code}
              className="card-container"
              onClick={() => navigate(`/chat/${group.course_code}`)}
              style={{
                cursor: 'pointer',
                transition: 'transform 0.2s ease, box-shadow 0.2s ease',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                minHeight: '140px',
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.transform = 'translateY(-4px)';
                e.currentTarget.style.boxShadow = '0 12px 24px rgba(0, 109, 119, 0.25)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 6px 16px rgba(0, 109, 119, 0.15)';
              }}
            >
              <div>
                <span
                  style={{
                    backgroundColor: 'rgba(20, 184, 166, 0.15)',
                    color: 'var(--accent)',
                    padding: '4px 8px',
                    borderRadius: 'var(--rounded-sm)',
                    fontSize: '0.75rem',
                    fontWeight: 600,
                    textTransform: 'uppercase',
                    display: 'inline-block',
                    marginBottom: '12px',
                  }}
                >
                  {group.course_code}
                </span>
                <h3
                  style={{
                    fontSize: '1.125rem',
                    fontWeight: 600,
                    color: 'var(--text-primary)',
                    lineHeight: 1.4,
                  }}
                >
                  {group.course_name}
                </h3>
              </div>
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  color: 'var(--primary)',
                  fontSize: '0.875rem',
                  fontWeight: 500,
                  marginTop: '12px',
                }}
              >
                Join Chat <span style={{ marginInlineStart: '4px' }}>→</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
