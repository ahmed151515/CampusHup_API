import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '@/app/providers/AuthProvider';
import { getRoleHomePath } from '@/components/RoleHome';

export const NotFoundPage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuth();

  const handleGoHome = () => {
    navigate(getRoleHomePath(user?.role));
  };

  return (
    <div
      style={{
        display: 'flex',
        minHeight: '100vh',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '16px',
        backgroundColor: 'var(--neutral-bg)',
      }}
    >
      <div
        className="card-container"
        style={{
          width: '100%',
          maxWidth: '460px',
          padding: '40px 32px',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          textAlign: 'center',
          boxShadow: '0 8px 24px rgba(0, 109, 119, 0.15)',
        }}
      >
        <span style={{ fontSize: '3rem', marginBottom: '16px' }} role="img" aria-label="magnifying glass">🔍</span>
        <h1
          style={{
            fontSize: '1.75rem',
            fontWeight: 700,
            color: 'var(--primary)',
            marginBottom: '12px',
          }}
        >
          Page Not Found
        </h1>
        <p
          style={{
            color: 'var(--text-secondary)',
            fontSize: '0.875rem',
            lineHeight: 1.5,
            marginBottom: '24px',
            maxWidth: '320px',
          }}
        >
          The page you're looking for doesn't exist or has been moved.
        </p>

        <button className="btn-primary" onClick={handleGoHome} style={{ width: '100%' }}>
          Go Home
        </button>
      </div>
    </div>
  );
};
