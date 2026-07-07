import React, { useState } from 'react';
import { z } from 'zod';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { ManagementFormModal } from '@/components/management/ManagementFormModal';
import { useMutation, useQueryClient, useQuery } from '@tanstack/react-query';
import { apiClient } from '@/lib/apiClient';

export type CourseSlot = {
  id: number;
  curriculum_level: number;
  type: 'REQUIRED' | 'ELECTIVE';
  course: string | null;
  course_name?: string;
  eligible_courses?: string[];
  semester?: 'FALL' | 'SPRING' | 'SUMMER';
  is_active?: boolean;
};

const slotSchema = z.object({
  type: z.enum(['REQUIRED', 'ELECTIVE']),
  course: z.string().optional().nullable(),
  semester: z.enum(['FALL', 'SPRING', 'SUMMER']).optional(),
  is_active: z.boolean().optional(),
}).superRefine((data, ctx) => {
  if (data.type === 'REQUIRED' && !data.course) {
    ctx.addIssue({
      code: z.ZodIssueCode.custom,
      message: 'Course code is required for required slots',
      path: ['course']
    });
  }
});

type SlotFormData = z.infer<typeof slotSchema>;

export const AddSlotModal = ({ 
  isOpen, 
  onClose, 
  curriculumId, 
  levelId 
}: { 
  isOpen: boolean; 
  onClose: () => void; 
  curriculumId: string; 
  levelId: number; 
}) => {
  const queryClient = useQueryClient();
  const { register, handleSubmit, reset, watch, formState: { errors } } = useForm<SlotFormData>({
    resolver: zodResolver(slotSchema),
    defaultValues: { type: 'REQUIRED', is_active: true, semester: 'FALL' }
  });

  const { data: courses } = useQuery({
    queryKey: ['courses'],
    queryFn: async () => {
      const res = await apiClient.get('/api/v1/courses/');
      return res.data.results || res.data;
    }
  });

  const type = watch('type');

  const createMutation = useMutation({
    mutationFn: async (data: SlotFormData) => {
      const payload = {
        ...data,
        course: data.type === 'REQUIRED' ? data.course : null,
      };
      return apiClient.post(`/api/v1/courses/curriculum/${curriculumId}/levels/${levelId}/slots/`, payload);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['curriculum-slots', curriculumId] });
      reset();
      onClose();
    }
  });

  return (
    <ManagementFormModal isOpen={isOpen} onClose={onClose} title="Add Course Slot">
      <form onSubmit={handleSubmit((data) => createMutation.mutate(data))}>
        <div className="form-group">
          <label>Type</label>
          <select className="form-control" {...register('type')}>
            <option value="REQUIRED">Required</option>
            <option value="ELECTIVE">Elective</option>
          </select>
        </div>
        
        {type === 'REQUIRED' && (
          <div className="form-group">
            <label>Course Code</label>
            <select className="form-control" {...register('course')}>
              <option value="">Select a course...</option>
              {Array.isArray(courses) && courses.map((c: any) => (
                <option key={c.course_code} value={c.course_code}>
                  {c.course_code} - {c.course_name}
                </option>
              ))}
            </select>
            {errors.course && <div className="form-error">{errors.course.message}</div>}
          </div>
        )}
        
        <div className="form-group">
          <label>Semester</label>
          <select className="form-control" {...register('semester')}>
            <option value="FALL">Fall</option>
            <option value="SPRING">Spring</option>
            <option value="SUMMER">Summer</option>
          </select>
        </div>

        <div className="form-group" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <input type="checkbox" id="is_active" {...register('is_active')} />
          <label htmlFor="is_active" style={{ margin: 0 }}>Active</label>
        </div>

        {createMutation.isError && (
          <div className="form-error">
            {(createMutation.error as any)?.response?.data?.detail || createMutation.error.message}
          </div>
        )}

        <div className="modal-footer" style={{ padding: 0, marginTop: '24px', border: 'none' }}>
          <button type="button" className="btn-outline" onClick={onClose}>Cancel</button>
          <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
            {createMutation.isPending ? 'Saving...' : 'Save'}
          </button>
        </div>
      </form>
    </ManagementFormModal>
  );
};

export const EditSlotModal = ({ 
  isOpen, 
  onClose, 
  curriculumId, 
  slot 
}: { 
  isOpen: boolean; 
  onClose: () => void; 
  curriculumId: string; 
  slot: CourseSlot | null; 
}) => {
  const queryClient = useQueryClient();
  const [courseCode, setCourseCode] = useState('');

  const addEligibleMutation = useMutation({
    mutationFn: async (code: string) => {
      if (!slot) throw new Error("No slot");
      return apiClient.post(`/api/v1/courses/curriculum/${curriculumId}/levels/${slot.curriculum_level}/slots/${slot.id}/eligible-courses/`, {
        course: code
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['curriculum-slots', curriculumId] });
      setCourseCode('');
    }
  });

  const removeEligibleMutation = useMutation({
    mutationFn: async (code: string) => {
      if (!slot) throw new Error("No slot");
      return apiClient.delete(`/api/v1/courses/curriculum/${curriculumId}/levels/${slot.curriculum_level}/slots/${slot.id}/eligible-courses/${code}/`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['curriculum-slots', curriculumId] });
    }
  });

  if (!slot) return null;

  return (
    <ManagementFormModal isOpen={isOpen} onClose={onClose} title="Edit Course Slot">
      <div style={{ marginBottom: '16px' }}>
        <strong>Type:</strong> {slot.type}
      </div>
      <div style={{ marginBottom: '16px' }}>
        <strong>Semester:</strong> {slot.semester}
      </div>
      {slot.type === 'REQUIRED' && (
        <div style={{ marginBottom: '16px' }}>
          <strong>Required Course:</strong> {slot.course}
        </div>
      )}

      {slot.type === 'ELECTIVE' && (
        <div style={{ borderTop: '1px solid var(--neutral-surface-variant)', paddingTop: '16px', marginTop: '16px' }}>
          <h4 style={{ margin: '0 0 12px 0' }}>Eligible Courses</h4>
          
          <div style={{ display: 'flex', gap: '8px', marginBottom: '16px' }}>
            <input 
              type="text" 
              className="form-control" 
              placeholder="Course Code (e.g. CS101)" 
              value={courseCode}
              onChange={(e) => setCourseCode(e.target.value)}
            />
            <button 
              type="button" 
              className="btn-primary" 
              onClick={() => {
                if (courseCode.trim()) addEligibleMutation.mutate(courseCode.trim());
              }}
              disabled={!courseCode.trim() || addEligibleMutation.isPending}
            >
              Add
            </button>
          </div>

          {(addEligibleMutation.isError || removeEligibleMutation.isError) && (
            <div className="form-error" style={{ marginBottom: '12px' }}>
              {(addEligibleMutation.error as any)?.response?.data?.detail || 
               (removeEligibleMutation.error as any)?.response?.data?.detail || 
               'Operation failed'}
            </div>
          )}

          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {slot.eligible_courses?.length === 0 ? (
              <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>No eligible courses added.</div>
            ) : (
              slot.eligible_courses?.map(course => (
                <div key={course} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '8px 12px', backgroundColor: 'var(--neutral-surface)', borderRadius: '4px', border: '1px solid var(--neutral-surface-variant)' }}>
                  <span style={{ fontWeight: 600, fontSize: '0.875rem' }}>{course}</span>
                  <button 
                    type="button" 
                    className="btn-outline" 
                    style={{ padding: '2px 8px', fontSize: '0.75rem', color: 'var(--error)', borderColor: 'var(--error)' }}
                    onClick={() => removeEligibleMutation.mutate(course)}
                    disabled={removeEligibleMutation.isPending}
                  >
                    Remove
                  </button>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      <div className="modal-footer" style={{ padding: 0, marginTop: '24px', border: 'none' }}>
        <button type="button" className="btn-outline" onClick={onClose}>Close</button>
      </div>
    </ManagementFormModal>
  );
};
