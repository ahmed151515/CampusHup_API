import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { apiClient } from '@/lib/apiClient';

export const DepartmentDetailsPage: React.FC = () => {
  const { code } = useParams<{ code: string }>();
  const navigate = useNavigate();

  const { data: department, isLoading: loadingDept, error: errorDept } = useQuery({
    queryKey: ['department', code],
    queryFn: async () => {
      const res = await apiClient.get(`/api/v1/accounts/departments/${code}/`);
      return res.data;
    },
    enabled: !!code
  });
  if (loadingDept) return <div style={{ padding: '24px' }}>Loading department details...</div>;
  if (errorDept) return <div style={{ padding: '24px', color: 'var(--error)' }}>Failed to load department.</div>;

  return (
    <div style={{ padding: '32px', maxWidth: '1200px', margin: '0 auto' }}>
      <button 
        className="btn-outline" 
        style={{ marginBottom: '24px' }} 
        onClick={() => navigate('/admin/departments')}
      >
        ← Back to Departments
      </button>

      <div style={{ backgroundColor: 'var(--neutral-surface)', padding: '24px', borderRadius: '12px', marginBottom: '32px', border: '1px solid var(--neutral-surface-variant)' }}>
        <h1 style={{ margin: '0 0 8px 0', color: 'var(--primary-dark)' }}>{department?.name}</h1>
        <p style={{ margin: '0 0 16px 0', color: 'var(--text-secondary)' }}>Code: <strong>{department?.code}</strong></p>
        <p style={{ margin: 0 }}>{department?.description || 'No description provided.'}</p>
      </div>
    </div>
  );
};
