import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '@/lib/apiClient';

export const StudentDetailsPage: React.FC = () => {
  const { code } = useParams<{ code: string }>(); // code is college_id
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [curriculumId, setCurriculumId] = useState('');

  const { data: student, isLoading, error } = useQuery({
    queryKey: ['student', code],
    queryFn: async () => {
      const res = await apiClient.get(`/api/v1/accounts/students/${code}/`);
      return res.data;
    },
    enabled: !!code
  });

  const assignCurriculumMutation = useMutation({
    mutationFn: async (id: number) => {
      return apiClient.patch(`/api/v1/accounts/students/${code}/assign-curriculum/`, { curriculum: id });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['student', code] });
      setCurriculumId('');
    }
  });

  const refreshGpaMutation = useMutation({
    mutationFn: async () => {
      return apiClient.post(`/api/v1/accounts/students/${code}/refresh-gpa/`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['student', code] });
    }
  });

  const handleAssignCurriculum = (e: React.FormEvent) => {
    e.preventDefault();
    if (curriculumId) {
      assignCurriculumMutation.mutate(parseInt(curriculumId, 10));
    }
  };

  if (isLoading) return <div style={{ padding: '24px' }}>Loading student details...</div>;
  if (error) return <div style={{ padding: '24px', color: 'var(--error)' }}>Failed to load student.</div>;

  return (
    <div style={{ padding: '32px', maxWidth: '1200px', margin: '0 auto' }}>
      <button 
        className="btn-outline" 
        style={{ marginBottom: '24px' }} 
        onClick={() => navigate('/admin/students')}
      >
        ← Back to Students
      </button>

      <div style={{ backgroundColor: 'var(--neutral-surface)', padding: '24px', borderRadius: '12px', marginBottom: '32px', border: '1px solid var(--neutral-surface-variant)' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <div>
            <h1 style={{ margin: '0 0 8px 0', color: 'var(--primary-dark)' }}>{student?.first_name} {student?.last_name}</h1>
            <p style={{ margin: '0 0 16px 0', color: 'var(--text-secondary)' }}>ID: <strong>{student?.college_id}</strong></p>
            <p style={{ margin: 0, color: 'var(--text-primary)' }}>Email: {student?.email}</p>
            <p style={{ margin: '8px 0 0 0', color: 'var(--text-primary)' }}>Department: {student?.department || 'N/A'}</p>
            <p style={{ margin: '8px 0 0 0', color: 'var(--text-primary)' }}>Join Year: {student?.student_profile?.join_date_year}</p>
          </div>
          <div style={{ textAlign: 'right' }}>
            <div style={{ marginBottom: '16px' }}>
              <span style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--primary)' }}>
                GPA: {student?.student_profile?.gpa || 'N/A'}
              </span>
            </div>
            <button 
              className="btn-primary" 
              onClick={() => refreshGpaMutation.mutate()}
              disabled={refreshGpaMutation.isPending}
            >
              {refreshGpaMutation.isPending ? 'Refreshing...' : 'Refresh GPA'}
            </button>
            {refreshGpaMutation.isError && (
              <div style={{ color: 'var(--error)', marginTop: '8px', fontSize: '0.875rem' }}>
                Failed to refresh GPA: {(refreshGpaMutation.error as any)?.response?.data?.detail || refreshGpaMutation.error.message}
              </div>
            )}
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '32px', maxWidth: '600px' }}>
        <div>
          <h2 style={{ marginBottom: '16px', color: 'var(--text-primary)' }}>Curriculum Assignment</h2>
          
          <div style={{ padding: '16px', backgroundColor: 'var(--neutral-surface)', borderRadius: '8px', marginBottom: '24px', border: '1px solid var(--neutral-surface-variant)' }}>
            <p style={{ margin: '0 0 8px 0', color: 'var(--text-secondary)' }}>Current Curriculum ID:</p>
            <p style={{ margin: 0, fontWeight: 700, fontSize: '1.125rem', color: student?.student_profile?.curriculum ? 'var(--text-primary)' : 'var(--text-secondary)' }}>
              {student?.student_profile?.curriculum || 'Not Assigned'}
            </p>
          </div>

          <form onSubmit={handleAssignCurriculum} style={{ display: 'flex', gap: '12px', alignItems: 'flex-start' }}>
            <div style={{ flex: 1 }}>
              <input 
                type="number"
                className="form-control" 
                placeholder="Enter Curriculum ID" 
                value={curriculumId}
                onChange={(e) => setCurriculumId(e.target.value)}
              />
            </div>
            <button type="submit" className="btn-primary" disabled={assignCurriculumMutation.isPending || !curriculumId}>
              Assign Curriculum
            </button>
          </form>
          {assignCurriculumMutation.isError && (
            <div style={{ color: 'var(--error)', marginTop: '8px', fontSize: '0.875rem' }}>
              {(assignCurriculumMutation.error as any)?.response?.data?.detail || assignCurriculumMutation.error.message}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
