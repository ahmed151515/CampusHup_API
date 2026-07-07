import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '@/lib/apiClient';

export const FacultyDetailsPage: React.FC = () => {
  const { code } = useParams<{ code: string }>(); // code is college_id
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data: faculty, isLoading, error } = useQuery({
    queryKey: ['faculty', code],
    queryFn: async () => {
      const res = await apiClient.get(`/api/v1/accounts/faculty/${code}/`);
      return res.data;
    },
    enabled: !!code
  });

  const deactivateMutation = useMutation({
    mutationFn: async () => {
      return apiClient.delete(`/api/v1/accounts/faculty/${code}/`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['faculty', code] });
    }
  });

  if (isLoading) return <div style={{ padding: '24px' }}>Loading faculty details...</div>;
  if (error) return <div style={{ padding: '24px', color: 'var(--error)' }}>Failed to load faculty.</div>;

  return (
    <div style={{ padding: '32px', maxWidth: '1200px', margin: '0 auto' }}>
      <button 
        className="btn-outline" 
        style={{ marginBottom: '24px' }} 
        onClick={() => navigate('/admin/faculty')}
      >
        ← Back to Faculty
      </button>

      <div style={{ backgroundColor: 'var(--neutral-surface)', padding: '24px', borderRadius: '12px', marginBottom: '32px', border: '1px solid var(--neutral-surface-variant)' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <div>
            <h1 style={{ margin: '0 0 8px 0', color: 'var(--primary-dark)' }}>{faculty?.first_name} {faculty?.last_name}</h1>
            <p style={{ margin: '0 0 16px 0', color: 'var(--text-secondary)' }}>ID: <strong>{faculty?.college_id}</strong></p>
            <p style={{ margin: 0, color: 'var(--text-primary)' }}>Email: {faculty?.email}</p>
            <p style={{ margin: '8px 0 0 0', color: 'var(--text-primary)' }}>Department: {faculty?.department || 'N/A'}</p>
          </div>
          <div style={{ textAlign: 'right' }}>
            <div style={{ marginBottom: '16px' }}>
              <span style={{ fontSize: '0.875rem', fontWeight: 600, color: faculty?.is_active ? 'green' : 'red' }}>
                {faculty?.is_active ? 'Status: Active' : 'Status: Inactive'}
              </span>
            </div>
            {faculty?.is_active && (
              <button 
                className="btn-outline" 
                style={{ borderColor: 'var(--error)', color: 'var(--error)' }}
                onClick={() => {
                  if (window.confirm('Are you sure you want to deactivate this faculty account?')) {
                    deactivateMutation.mutate();
                  }
                }}
                disabled={deactivateMutation.isPending}
              >
                {deactivateMutation.isPending ? 'Deactivating...' : 'Deactivate Account'}
              </button>
            )}
            {deactivateMutation.isError && (
              <div style={{ color: 'var(--error)', marginTop: '8px', fontSize: '0.875rem' }}>
                Failed to deactivate: {(deactivateMutation.error as any)?.response?.data?.detail || deactivateMutation.error.message}
              </div>
            )}
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '32px' }}>
        <div>
          <h2 style={{ marginBottom: '16px', color: 'var(--text-primary)' }}>Assignment History</h2>
          
          <div style={{ padding: '24px', backgroundColor: 'var(--neutral-surface)', borderRadius: '8px', textAlign: 'center', color: 'var(--text-secondary)', border: '1px solid var(--neutral-surface-variant)' }}>
            <p>Faculty assignment history is currently not retrievable via a dedicated global endpoint.</p>
            <p style={{ fontSize: '0.875rem' }}>To view assignments for a specific course, please use the Course-Faculty assignment page.</p>
          </div>
        </div>
      </div>
    </div>
  );
};
