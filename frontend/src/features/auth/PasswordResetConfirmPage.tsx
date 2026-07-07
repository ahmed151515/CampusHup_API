import React, { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as z from 'zod';
import { useSearchParams, Link } from 'react-router-dom';
import { confirmPasswordReset } from './authApi';

const confirmSchema = z.object({
  password: z.string().min(8, 'Password must be at least 8 characters long'),
  confirm_password: z.string().min(8, 'Confirm Password must be at least 8 characters long'),
}).refine((data) => data.password === data.confirm_password, {
  message: 'Passwords do not match',
  path: ['confirm_password'],
});

type ConfirmSchemaType = z.infer<typeof confirmSchema>;

export const PasswordResetConfirmPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const code = searchParams.get('code');

  const [isLoading, setIsLoading] = useState(false);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);
  const [codeError, setCodeError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ConfirmSchemaType>({
    resolver: zodResolver(confirmSchema),
  });

  useEffect(() => {
    if (!code) {
      setCodeError('Reset code is missing or invalid. Please request a new password reset link.');
    }
  }, [code]);

  const onSubmit = async (data: ConfirmSchemaType) => {
    if (!code) return;
    setIsLoading(true);
    setApiError(null);
    setSuccessMessage(null);
    try {
      const response = await confirmPasswordReset({ code, password: data.password });
      setSuccessMessage(response.detail || 'Your password has been reset successfully.');
    } catch (err: any) {
      console.error(err);
      const detail = err.response?.data?.detail || err.response?.data?.message || 'Failed to reset password.';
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
            Create New Password
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
            Enter your new secure password below
          </p>
        </div>

        {codeError ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', textAlign: 'center' }}>
            <div
              style={{
                backgroundColor: 'rgba(229, 115, 115, 0.1)',
                border: '1px solid var(--error)',
                color: 'var(--error)',
                padding: '16px',
                borderRadius: 'var(--rounded-md)',
                fontSize: '0.875rem',
                lineHeight: 1.5,
              }}
            >
              {codeError}
            </div>
            <Link to="/password-reset" className="btn-primary" style={{ textDecoration: 'none' }}>
              Request New Reset Link
            </Link>
          </div>
        ) : successMessage ? (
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
              Proceed to Login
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
                New Password
              </label>
              <input
                type="password"
                className="form-input"
                placeholder="At least 8 characters"
                {...register('password')}
                disabled={isLoading}
              />
              <ul
                style={{
                  fontSize: '0.75rem',
                  color: 'var(--text-secondary)',
                  margin: '4px 0 0 16px',
                  padding: 0,
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '2px',
                }}
              >
                <li>Minimum 8 characters</li>
                <li>Not too similar to your personal information</li>
                <li>Not a commonly used password</li>
                <li>Not entirely numeric</li>
              </ul>
              {errors.password ? (
                <span style={{ color: 'var(--error)', fontSize: '0.75rem' }}>
                  {errors.password.message}
                </span>
              ) : null}
            </div>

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
                Confirm New Password
              </label>
              <input
                type="password"
                className="form-input"
                placeholder="Re-enter new password"
                {...register('confirm_password')}
                disabled={isLoading}
              />
              {errors.confirm_password ? (
                <span style={{ color: 'var(--error)', fontSize: '0.75rem' }}>
                  {errors.confirm_password.message}
                </span>
              ) : null}
            </div>

            <button
              type="submit"
              className="btn-primary"
              disabled={isLoading}
              style={{ width: '100%', marginTop: '8px' }}
            >
              {isLoading ? 'Resetting Password...' : 'Reset Password'}
            </button>

            <div style={{ textAlign: 'center', marginTop: '12px' }}>
              <Link
                to="/password-reset"
                style={{
                  fontSize: '0.875rem',
                  color: 'var(--primary)',
                  textDecoration: 'none',
                  fontWeight: 500,
                }}
              >
                Cancel and Start Over
              </Link>
            </div>
          </form>
        )}
      </div>
    </div>
  );
};
