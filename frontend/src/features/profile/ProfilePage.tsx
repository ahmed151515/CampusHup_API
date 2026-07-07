import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { fetchCurrentUser } from '@/features/auth/authApi';
import { buildProfileSections } from './profileUtils';
import type { ProfileSection } from './types';
import { LoadingSpinner } from '@/components/LoadingSpinner';

export const ProfilePage: React.FC = () => {
  const [sections, setSections] = useState<ProfileSection[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadProfile = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const payload = await fetchCurrentUser();
      const resolvedSections = buildProfileSections(payload as any);
      setSections(resolvedSections);
    } catch (err: any) {
      console.error('Failed to load profile:', err);
      setError('Failed to load user profile. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadProfile();
  }, []);

  if (isLoading) {
    return (
      <div style={{ display: 'flex', minHeight: '80vh', alignItems: 'center', justifyContent: 'center' }}>
        <LoadingSpinner label="Loading profile..." />
      </div>
    );
  }

  return (
    <div style={{ padding: '32px 24px', maxWidth: '800px', margin: '0 auto' }}>
      {/* Header */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '32px',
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
          <h1
            style={{
              fontSize: '2rem',
              fontWeight: 700,
              color: 'var(--primary)',
              textWrap: 'balance',
            }}
          >
            My Profile
          </h1>
        </div>
      </div>

      {error ? (
        <div className="card-container" style={{ textAlign: 'center', borderColor: 'var(--error)', padding: '24px' }}>
          <p style={{ color: 'var(--error)', marginBottom: '16px', fontWeight: 500 }}>{error}</p>
          <button className="btn-primary" onClick={loadProfile}>
            Retry
          </button>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {sections.map((section) => (
            <div
              key={section.section_title}
              className="card-container"
              style={{
                boxShadow: '0 6px 16px rgba(0, 109, 119, 0.15)',
                display: 'flex',
                flexDirection: 'column',
                gap: '16px',
              }}
            >
              <h2
                style={{
                  fontSize: '1.25rem',
                  fontWeight: 600,
                  color: 'var(--primary)',
                  borderBottom: '1px solid var(--neutral-surface-variant)',
                  paddingBottom: '8px',
                }}
              >
                {section.section_title}
              </h2>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                {section.items.map((item, index) => (
                  <div
                    key={index}
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      padding: '12px',
                      borderRadius: 'var(--rounded-md)',
                      backgroundColor: 'var(--neutral-surface-variant)',
                    }}
                  >
                    <span
                      style={{
                        fontSize: '0.875rem',
                        fontWeight: 600,
                        color: 'var(--text-secondary)',
                      }}
                    >
                      {item.label}
                    </span>
                    <span
                      style={{
                        fontSize: '0.875rem',
                        fontWeight: 500,
                        color: 'var(--text-primary)',
                        textAlign: 'end',
                        wordBreak: 'break-word',
                      }}
                    >
                      {item.value}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
