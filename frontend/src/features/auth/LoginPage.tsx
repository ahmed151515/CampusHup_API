import React, { useState, useEffect, useRef } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as z from 'zod';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '@/app/providers/AuthProvider';
import { getRoleHomePath } from '@/components/RoleHome';

const loginSchema = z.object({
  college_id: z.string().min(1, 'College ID is required'),
  password: z.string().min(1, 'Password is required'),
});

type LoginSchemaType = z.infer<typeof loginSchema>;

export const LoginPage: React.FC = () => {
  const { login, sessionStatus } = useAuth();
  const navigate = useNavigate();
  const [showPassword, setShowPassword] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  // Hold the destination computed from the resolved user so the useEffect
  // can fire navigate() AFTER React has committed the updated sessionStatus
  // to all context consumers (including ProtectedRoute).
  const pendingNavigate = useRef<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginSchemaType>({
    resolver: zodResolver(loginSchema),
  });

  // Navigate only after React has flushed sessionStatus = 'authenticated'
  // to every consumer. If we call navigate() synchronously inside onSubmit,
  // ProtectedRoute still sees the stale 'anonymous' status and bounces back.
  useEffect(() => {
    if (sessionStatus === 'authenticated' && pendingNavigate.current) {
      const destination = pendingNavigate.current;
      pendingNavigate.current = null;
      navigate(destination, { replace: true });
    }
  }, [sessionStatus, navigate]);

  const onSubmit = async (data: LoginSchemaType) => {
    setIsLoading(true);
    setApiError(null);
    try {
      const me = await login(data.college_id, data.password);
      // Store destination BEFORE React batches the state update so the
      // effect above can read it when sessionStatus flips to 'authenticated'.
      pendingNavigate.current = getRoleHomePath(me.role);
      setIsLoading(false);
    } catch (err: any) {
      console.error(err);
      const detail = err.response?.data?.detail || err.response?.data?.message || 'Invalid login credentials.';
      setApiError(detail);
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
              fontSize: '1.75rem',
              fontWeight: 700,
              color: 'var(--primary)',
              marginBottom: '8px',
              textWrap: 'balance',
            }}
          >
            CampusHub
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
            Sign in to access your course workspace
          </p>
        </div>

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
              Password
            </label>
            <div style={{ position: 'relative' }}>
              <input
                type={showPassword ? 'text' : 'password'}
                className="form-input"
                placeholder="Enter password"
                {...register('password')}
                disabled={isLoading}
                style={{ paddingInlineEnd: '48px' }}
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                style={{
                  position: 'absolute',
                  insetInlineEnd: '12px',
                  top: '50%',
                  transform: 'translateY(-50%)',
                  background: 'none',
                  border: 'none',
                  color: 'var(--text-secondary)',
                  cursor: 'pointer',
                  fontSize: '0.75rem',
                  fontWeight: 600,
                }}
              >
                {showPassword ? 'Hide' : 'Show'}
              </button>
            </div>
            {errors.password ? (
              <span style={{ color: 'var(--error)', fontSize: '0.75rem' }}>
                {errors.password.message}
              </span>
            ) : null}
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '4px' }}>
            <Link
              to="/password-reset"
              style={{
                fontSize: '0.875rem',
                color: 'var(--primary)',
                textDecoration: 'none',
                fontWeight: 500,
              }}
            >
              Forgot Password?
            </Link>
          </div>

          <button
            type="submit"
            className="btn-primary"
            disabled={isLoading}
            style={{ width: '100%', marginTop: '8px' }}
          >
            {isLoading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>
      </div>
    </div>
  );
};
