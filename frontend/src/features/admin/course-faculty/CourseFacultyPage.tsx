import React, { useState } from 'react';
import { z } from 'zod';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { ManagementPage } from '@/components/management/ManagementPage';
import type { Column } from '@/components/management/ManagementPage';
import { ManagementFormModal } from '@/components/management/ManagementFormModal';
import { ConfirmDeleteDialog } from '@/components/management/ConfirmDeleteDialog';
import { useCrud } from '@/features/admin/api/useCrud';
import { apiClient } from '@/lib/apiClient';
import { useQuery } from '@tanstack/react-query';

const semesterEnum = z.enum(['Fall', 'Spring', 'Summer']);

const courseFacultySchema = z.object({
  faculty: z.string().min(1, 'Faculty ID is required'),
  academic_year: z.string().regex(/^\d{4}-\d{4}$/, 'Format: YYYY-YYYY (e.g. 2025-2026)'),
  semester: semesterEnum,
  is_active: z.boolean().default(true),
});

type CourseFaculty = z.infer<typeof courseFacultySchema> & {
  id: number;
  faculty_name?: string;
  course?: string;
};

export const CourseFacultyPage: React.FC = () => {
  const [selectedCourse, setSelectedCourse] = useState<string>('');

  const { data: courses, isLoading: loadingCourses } = useQuery({
    queryKey: ['courses'],
    queryFn: async () => {
      const res = await apiClient.get('/api/v1/courses/');
      return res.data?.results || res.data;
    }
  });

  const { useList, useCreate, useUpdate, useDelete } = useCrud<CourseFaculty, z.infer<typeof courseFacultySchema>>({
    queryKey: ['course-faculty', selectedCourse],
    endpoint: selectedCourse ? `/api/v1/courses/${selectedCourse}/faculty/` : '',
    idField: 'id',
  });

  // Only fetch if a course is selected
  const { data: assignments, isLoading, error } = useList({ enabled: !!selectedCourse });
  const createMutation = useCreate();
  const updateMutation = useUpdate();
  const deleteMutation = useDelete();

  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingAssignment, setEditingAssignment] = useState<CourseFaculty | null>(null);
  const [deletingAssignment, setDeletingAssignment] = useState<CourseFaculty | null>(null);

  const { register, handleSubmit, reset, formState: { errors } } = useForm<z.infer<typeof courseFacultySchema>>({
    resolver: zodResolver(courseFacultySchema),
  });

  const openAdd = () => {
    if (!selectedCourse) return;
    setEditingAssignment(null);
    reset({ 
      faculty: '', 
      academic_year: '2025-2026', 
      semester: 'Fall', 
      is_active: true 
    });
    setIsModalOpen(true);
  };

  const openEdit = (assignment: CourseFaculty) => {
    setEditingAssignment(assignment);
    reset({
      faculty: assignment.faculty,
      academic_year: assignment.academic_year,
      semester: assignment.semester,
      is_active: assignment.is_active ?? true,
    });
    setIsModalOpen(true);
  };

  const onSubmit = (data: z.infer<typeof courseFacultySchema>) => {
    if (editingAssignment) {
      updateMutation.mutate(
        { id: editingAssignment.id.toString(), data },
        { onSuccess: () => setIsModalOpen(false) }
      );
    } else {
      createMutation.mutate(data, { onSuccess: () => setIsModalOpen(false) });
    }
  };

  const columns: Column<CourseFaculty>[] = [
    { header: 'Faculty Name', accessor: (item) => item.faculty_name || item.faculty },
    { header: 'Faculty ID', accessor: 'faculty' },
    { header: 'Term', accessor: (item) => `${item.semester} ${item.academic_year}` },
    { header: 'Active', accessor: (item) => (item.is_active ? 'Yes' : 'No') },
  ];

  return (
    <>
      <div style={{ marginBottom: '24px' }}>
        <label style={{ display: 'block', marginBottom: '8px', fontWeight: 'bold' }}>Select Course to Manage Faculty</label>
        <select 
          className="form-control" 
          value={selectedCourse} 
          onChange={(e) => setSelectedCourse(e.target.value)}
          style={{ maxWidth: '400px' }}
        >
          <option value="">-- Select a Course --</option>
          {Array.isArray(courses) && courses.map((course: any) => (
            <option key={course.course_code} value={course.course_code}>
              {course.course_code} - {course.course_name}
            </option>
          ))}
        </select>
      </div>

      {selectedCourse ? (
        <ManagementPage<CourseFaculty>
          title={`Faculty for Course ${selectedCourse}`}
          description="Manage faculty assigned to teach this course."
          data={assignments}
          columns={columns}
          isLoading={isLoading}
          error={error}
          keyExtractor={(item) => item.id.toString()}
          onAdd={openAdd}
          onEdit={openEdit}
          onDelete={setDeletingAssignment}
        />
      ) : (
        <div style={{ padding: '48px', textAlign: 'center', backgroundColor: 'var(--neutral-surface)', borderRadius: '12px' }}>
          Please select a course to view and manage its faculty assignments.
        </div>
      )}

      <ManagementFormModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title={editingAssignment ? 'Edit Assignment' : 'Add Assignment'}
      >
        <form onSubmit={handleSubmit(onSubmit)}>
          <div className="form-group">
            <label>Faculty ID (College ID)</label>
            <input className="form-control" {...register('faculty')} disabled={!!editingAssignment} />
            {errors.faculty && <div className="form-error">{errors.faculty.message}</div>}
          </div>
          <div className="form-group" style={{ display: 'flex', gap: '16px' }}>
            <div style={{ flex: 1 }}>
              <label>Academic Year</label>
              <input className="form-control" placeholder="2025-2026" {...register('academic_year')} />
              {errors.academic_year && <div className="form-error">{errors.academic_year.message}</div>}
            </div>
            <div style={{ flex: 1 }}>
              <label>Semester</label>
              <select className="form-control" {...register('semester')}>
                <option value="Fall">Fall</option>
                <option value="Spring">Spring</option>
                <option value="Summer">Summer</option>
              </select>
              {errors.semester && <div className="form-error">{errors.semester.message}</div>}
            </div>
          </div>
          <div className="form-group" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <input type="checkbox" {...register('is_active')} id="is_active" />
            <label htmlFor="is_active" style={{ margin: 0 }}>Active</label>
          </div>
          
          {createMutation.isError && <div className="form-error">{(createMutation.error as any)?.response?.data?.detail || createMutation.error.message}</div>}
          {updateMutation.isError && <div className="form-error">{(updateMutation.error as any)?.response?.data?.detail || updateMutation.error.message}</div>}
          
          <div className="modal-footer" style={{ padding: 0, marginTop: '24px', border: 'none' }}>
            <button type="button" className="btn-outline" onClick={() => setIsModalOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={createMutation.isPending || updateMutation.isPending}>
              {createMutation.isPending || updateMutation.isPending ? 'Saving...' : 'Save'}
            </button>
          </div>
        </form>
      </ManagementFormModal>

      <ConfirmDeleteDialog
        isOpen={!!deletingAssignment}
        title="Remove Faculty Assignment"
        itemName={deletingAssignment ? `${deletingAssignment.faculty_name} from ${selectedCourse}` : ''}
        isDeleting={deleteMutation.isPending}
        onClose={() => setDeletingAssignment(null)}
        onConfirm={() => {
          if (deletingAssignment) {
            deleteMutation.mutate(deletingAssignment.id.toString(), {
              onSuccess: () => setDeletingAssignment(null)
            });
          }
        }}
      />
      {deleteMutation.isError && (
        <div style={{ position: 'fixed', bottom: 20, right: 20, background: 'var(--error)', color: 'white', padding: '12px 24px', borderRadius: '8px', zIndex: 9999 }}>
          Delete failed: {(deleteMutation.error as any)?.response?.data?.detail || deleteMutation.error.message}
        </div>
      )}
    </>
  );
};
