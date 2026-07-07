import React from 'react';
import { Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '@/app/providers/AuthProvider';
import { LoadingSpinner } from '@/components/LoadingSpinner';

export const AdminRoute: React.FC = () => {
  const { sessionStatus, user } = useAuth();

  if (sessionStatus === 'authenticating' || sessionStatus === 'refreshing') {
    return <LoadingSpinner label="Authenticating session..." />;
  }

  if (sessionStatus === 'anonymous' || sessionStatus === 'expired') {
    return <Navigate to="/login" replace />;
  }

  if (user && user.role !== 'admin') {
    return <Navigate to="/403" replace />;
  }

  return <Outlet />;
};
