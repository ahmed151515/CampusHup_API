import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '@/app/providers/AuthProvider';

export const NavBar: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

  return (
    <nav
      style={{
        position: 'sticky',
        top: 0,
        zIndex: 100,
        backgroundColor: 'var(--neutral-surface)',
        borderBottom: '1px solid var(--neutral-surface-variant)',
        padding: '0 24px',
        height: '56px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        boxShadow: '0 2px 8px rgba(0,109,119,0.08)',
      }}
    >
      {/* Brand */}
      <Link
        to="/chat"
        style={{
          fontWeight: 700,
          fontSize: '1.125rem',
          color: 'var(--primary)',
          textDecoration: 'none',
          letterSpacing: '-0.02em',
        }}
      >
        CampusHub
      </Link>

      {/* Right side */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        {user ? (
          <span
            style={{
              fontSize: '0.8125rem',
              color: 'var(--text-secondary)',
              fontWeight: 500,
            }}
          >
            {user.first_name} {user.last_name}
          </span>
        ) : null}
        <Link
          to="/profile"
          style={{
            fontSize: '0.875rem',
            fontWeight: 600,
            color: 'var(--primary)',
            textDecoration: 'none',
            padding: '6px 14px',
            border: '1px solid var(--primary-light)',
            borderRadius: 'var(--rounded-md)',
            transition: 'background-color 0.15s ease',
          }}
          onMouseEnter={(e) =>
            (e.currentTarget.style.backgroundColor =
              'var(--neutral-surface-variant)')
          }
          onMouseLeave={(e) =>
            (e.currentTarget.style.backgroundColor = 'transparent')
          }
        >
          Profile
        </Link>
        <button
          className="btn-secondary"
          onClick={handleLogout}
          style={{ padding: '6px 14px', fontSize: '0.875rem' }}
        >
          Sign Out
        </button>
      </div>
    </nav>
  );
};
