import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '@/lib/apiClient';

export const CourseDetailsPage: React.FC = () => {
  const { code } = useParams<{ code: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [prereqInput, setPrereqInput] = useState('');

  const { data: course, isLoading, error } = useQuery({
    queryKey: ['course', code],
    queryFn: async () => {
      const res = await apiClient.get(`/api/v1/courses/${code}/`);
      return res.data;
    },
    enabled: !!code
  });

  const addPrereqMutation = useMutation({
    mutationFn: async (prerequisite: string) => {
      return apiClient.post(`/api/v1/courses/${code}/add-prerequisite/`, { prerequisite });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['course', code] });
      setPrereqInput('');
    }
  });

  const removePrereqMutation = useMutation({
    mutationFn: async (prerequisite: string) => {
      // Assuming remove takes the same body format as add
      return apiClient.post(`/api/v1/courses/${code}/remove-prerequisite/`, { prerequisite });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['course', code] });
    }
  });

  const handleAdd = (e: React.FormEvent) => {
    e.preventDefault();
    if (prereqInput.trim()) {
      addPrereqMutation.mutate(prereqInput.trim());
    }
  };

  if (isLoading) return <div style={{ padding: '24px' }}>Loading course details...</div>;
  if (error) return <div style={{ padding: '24px', color: 'var(--error)' }}>Failed to load course.</div>;

  return (
    <div style={{ padding: '32px', maxWidth: '1200px', margin: '0 auto' }}>
      <button 
        className="btn-outline" 
        style={{ marginBottom: '24px' }} 
        onClick={() => navigate('/admin/courses')}
      >
        ← Back to Courses
      </button>

      <div style={{ backgroundColor: 'var(--neutral-surface)', padding: '24px', borderRadius: '12px', marginBottom: '32px', border: '1px solid var(--neutral-surface-variant)' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <div>
            <h1 style={{ margin: '0 0 8px 0', color: 'var(--primary-dark)' }}>{course?.course_name}</h1>
            <p style={{ margin: '0 0 16px 0', color: 'var(--text-secondary)' }}>Code: <strong>{course?.course_code}</strong></p>
          </div>
          <div style={{ textAlign: 'right' }}>
            <span style={{ display: 'inline-block', backgroundColor: 'rgba(0,109,119,0.1)', color: 'var(--primary-dark)', padding: '4px 12px', borderRadius: '16px', fontWeight: 600 }}>
              {course?.credit_hours} Credits
            </span>
            <div style={{ marginTop: '8px' }}>
              <span style={{ fontSize: '0.875rem', color: course?.is_active ? 'green' : 'red' }}>
                {course?.is_active ? 'Active' : 'Inactive'}
              </span>
            </div>
          </div>
        </div>
        <p style={{ margin: 0 }}>{course?.description || 'No description provided.'}</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '32px', maxWidth: '600px' }}>
        <div>
          <h2 style={{ marginBottom: '16px', color: 'var(--text-primary)' }}>Prerequisites</h2>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginBottom: '24px' }}>
            {(!course?.prerequisites || course.prerequisites.length === 0) ? (
              <div style={{ padding: '16px', backgroundColor: 'var(--neutral-surface)', borderRadius: '8px', color: 'var(--text-secondary)' }}>
                No prerequisites assigned.
              </div>
            ) : (
              course.prerequisites.map((prereq: string) => (
                <div key={prereq} style={{ padding: '12px 16px', backgroundColor: 'white', borderRadius: '8px', border: '1px solid var(--neutral-surface-variant)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontWeight: 600 }}>{prereq}</span>
                  <button 
                    className="btn-outline" 
                    style={{ padding: '4px 8px', fontSize: '0.875rem', borderColor: 'var(--error)', color: 'var(--error)' }}
                    onClick={() => removePrereqMutation.mutate(prereq)}
                    disabled={removePrereqMutation.isPending}
                  >
                    Remove
                  </button>
                </div>
              ))
            )}
          </div>

          <form onSubmit={handleAdd} style={{ display: 'flex', gap: '12px', alignItems: 'flex-start' }}>
            <div style={{ flex: 1 }}>
              <input 
                className="form-control" 
                placeholder="Enter course code (e.g. CS101)" 
                value={prereqInput}
                onChange={(e) => setPrereqInput(e.target.value)}
              />
            </div>
            <button type="submit" className="btn-primary" disabled={addPrereqMutation.isPending || !prereqInput.trim()}>
              Add Prerequisite
            </button>
          </form>
          {addPrereqMutation.isError && (
            <div style={{ color: 'var(--error)', marginTop: '8px', fontSize: '0.875rem' }}>
              {(addPrereqMutation.error as any)?.response?.data?.detail || (addPrereqMutation.error as any)?.response?.data?.non_field_errors?.[0] || addPrereqMutation.error.message}
            </div>
          )}
          {removePrereqMutation.isError && (
            <div style={{ color: 'var(--error)', marginTop: '8px', fontSize: '0.875rem' }}>
              Failed to remove: {(removePrereqMutation.error as any)?.response?.data?.detail || removePrereqMutation.error.message}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
