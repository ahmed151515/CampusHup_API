import React from 'react';

interface LoadingSpinnerProps {
  label?: string;
}

export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({ label = 'Loading...' }) => {
  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '24px',
        minHeight: '200px',
      }}
    >
      <div
        style={{
          width: '40px',
          height: '40px',
          border: '4px solid #83C5BE',
          borderTop: '4px solid #006D77',
          borderRadius: '50%',
          animation: 'spin 1s linear infinite',
        }}
        role="status"
        aria-label={label}
      />
      <span
        style={{
          marginTop: '16px',
          fontSize: '0.875rem',
          color: '#6B7280',
          fontWeight: 500,
        }}
      >
        {label}
      </span>
      <style>{`
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
};
