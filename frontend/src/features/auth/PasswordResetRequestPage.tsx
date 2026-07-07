import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as z from 'zod';
import { Link } from 'react-router-dom';
import { requestPasswordReset } from './authApi';

const resetSchema = z.object({
  college_id: z.string().min(1, 'College ID is required'),
});

type ResetSchemaType = z.infer<typeof resetSchema>;

export const PasswordResetRequestPage: React.FC = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ResetSchemaType>({
    resolver: zodResolver(resetSchema),
  });

  const onSubmit = async (data: ResetSchemaType) => {
    setIsLoading(true);
    setApiError(null);
    setSuccessMessage(null);
    try {
      const response = await requestPasswordReset(data);
      setSuccessMessage(response.detail || 'Password reset request processed successfully.');
    } catch (err: any) {
      console.error(err);
      const detail = err.response?.data?.detail || err.response?.data?.message || 'Failed to request password reset.';
      setApiError(detail);
    } finally {
      setIsLoading(false);
    }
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
          maxWidth: '420px',
          padding: '32px',
          display: 'flex',
          flexDirection: 'column',
          boxShadow: '0 8px 24px rgba(0, 109, 119, 0.15)',
        }}
      >
        <div style={{ textAlign: 'center', marginBottom: '24px' }}>
          <h1
            style={{
              fontSize: '1.5rem',
              fontWeight: 700,
              color: 'var(--primary)',
              marginBottom: '8px',
              textWrap: 'balance',
            }}
          >
            Reset Password
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
            Enter your College ID to receive recovery instructions
          </p>
        </div>

        {successMessage ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', textAlign: 'center' }}>
            <div
              style={{
                backgroundColor: 'rgba(46, 125, 50, 0.1)',
                border: '1px solid var(--success, #2E7D32)',
                color: 'var(--success, #2E7D32)',
                padding: '16px',
                borderRadius: 'var(--rounded-md)',
                fontSize: '0.875rem',
                lineHeight: 1.5,
              }}
            >
              {successMessage}
            </div>
            <Link to="/login" className="btn-primary" style={{ textDecoration: 'none' }}>
              Back to Login
            </Link>
          </div>
        ) : (
          <form onSubmit={handleSubmit(onSubmit)} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            {apiError ? (
              <div
                style={{
                  backgroundColor: 'rgba(229, 115, 115, 0.1)',
                  border: '1px solid var(--error)',
                  color: 'var(--error)',
                  padding: '12px',
                  borderRadius: 'var(--rounded-md)',
                  fontSize: '0.875rem',
                  textAlign: 'center',
                }}
              >
                {apiError}
              </div>
            ) : null}

            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
              <label
                style={{
                  fontSize: '0.75rem',
                  fontWeight: 600,
                  color: 'var(--text-primary)',
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em',
                }}
              >
                College ID
              </label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g. 202603001"
                {...register('college_id')}
                disabled={isLoading}
              />
              {errors.college_id ? (
                <span style={{ color: 'var(--error)', fontSize: '0.75rem' }}>
                  {errors.college_id.message}
                </span>
              ) : null}
            </div>

            <button
              type="submit"
              className="btn-primary"
              disabled={isLoading}
              style={{ width: '100%', marginTop: '8px' }}
            >
              {isLoading ? 'Submitting...' : 'Send Recovery Link'}
            </button>

            <div style={{ textAlign: 'center', marginTop: '12px' }}>
              <Link
                to="/login"
                style={{
                  fontSize: '0.875rem',
                  color: 'var(--primary)',
                  textDecoration: 'none',
                  fontWeight: 500,
                }}
              >
                Back to Login
              </Link>
            </div>
          </form>
        )}
      </div>
    </div>
  );
};
