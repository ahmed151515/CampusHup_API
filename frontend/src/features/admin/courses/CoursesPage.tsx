import React, { useState } from 'react';
import { z } from 'zod';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { ManagementPage } from '@/components/management/ManagementPage';
import type { Column } from '@/components/management/ManagementPage';
import { ManagementFormModal } from '@/components/management/ManagementFormModal';
import { ConfirmDeleteDialog } from '@/components/management/ConfirmDeleteDialog';
import { useCrud } from '@/features/admin/api/useCrud';
import { useNavigate } from 'react-router-dom';

const courseSchema = z.object({
  course_code: z.string().min(1, 'Course code is required').max(20, 'Max 20 characters'),
  course_name: z.string().min(1, 'Course name is required').max(255, 'Max 255 characters'),
  description: z.string().optional(),
  credit_hours: z.coerce.number().min(0, 'Min 0'),
  is_active: z.boolean().default(true),
});

type Course = z.infer<typeof courseSchema> & {
  prerequisites?: string[];
};

export const CoursesPage: React.FC = () => {
  const navigate = useNavigate();
  const { useList, useCreate, useUpdate, useDelete } = useCrud<Course, z.infer<typeof courseSchema>>({
    queryKey: ['courses'],
    endpoint: '/api/v1/courses/',
    idField: 'course_code',
  });

  const { data: courses, isLoading, error } = useList();
  const createMutation = useCreate();
  const updateMutation = useUpdate();
  const deleteMutation = useDelete();

  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingCourse, setEditingCourse] = useState<Course | null>(null);
  const [deletingCourse, setDeletingCourse] = useState<Course | null>(null);

  const { register, handleSubmit, reset, formState: { errors } } = useForm<z.infer<typeof courseSchema>>({
    resolver: zodResolver(courseSchema),
  });

  const openAdd = () => {
    setEditingCourse(null);
    reset({ 
      course_code: '', 
      course_name: '', 
      description: '', 
      credit_hours: 3, 
      is_active: true 
    });
    setIsModalOpen(true);
  };

  const openEdit = (course: Course) => {
    setEditingCourse(course);
    reset({
      course_code: course.course_code,
      course_name: course.course_name,
      description: course.description,
      credit_hours: course.credit_hours,
      is_active: course.is_active ?? true,
    });
    setIsModalOpen(true);
  };

  const onSubmit = (data: z.infer<typeof courseSchema>) => {
    if (editingCourse) {
      updateMutation.mutate(
        { id: editingCourse.course_code, data },
        { onSuccess: () => setIsModalOpen(false) }
      );
    } else {
      createMutation.mutate(data, { onSuccess: () => setIsModalOpen(false) });
    }
  };

  const columns: Column<Course>[] = [
    { header: 'Code', accessor: 'course_code' },
    { header: 'Name', accessor: 'course_name' },
    { header: 'Credits', accessor: 'credit_hours' },
    { header: 'Active', accessor: (item) => (item.is_active ? 'Yes' : 'No') },
  ];

  return (
    <>
      <ManagementPage<Course>
        title="Courses"
        description="Manage the course catalog."
        data={courses}
        columns={columns}
        isLoading={isLoading}
        error={error}
        keyExtractor={(item) => item.course_code}
        onAdd={openAdd}
        onEdit={openEdit}
        onDelete={setDeletingCourse}
        actions={(course) => (
          <button className="btn-outline" onClick={() => navigate(`/admin/courses/${course.course_code}`)}>
            View Details
          </button>
        )}
      />

      <ManagementFormModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title={editingCourse ? 'Edit Course' : 'Add Course'}
      >
        <form onSubmit={handleSubmit(onSubmit)}>
          <div className="form-group">
            <label>Course Code</label>
            <input className="form-control" {...register('course_code')} disabled={!!editingCourse} />
            {errors.course_code && <div className="form-error">{errors.course_code.message}</div>}
          </div>
          <div className="form-group">
            <label>Course Name</label>
            <input className="form-control" {...register('course_name')} />
            {errors.course_name && <div className="form-error">{errors.course_name.message}</div>}
          </div>
          <div className="form-group">
            <label>Description</label>
            <textarea className="form-control" {...register('description')} rows={3} />
            {errors.description && <div className="form-error">{errors.description.message}</div>}
          </div>
          <div className="form-group">
            <label>Credit Hours</label>
            <input className="form-control" type="number" {...register('credit_hours')} />
            {errors.credit_hours && <div className="form-error">{errors.credit_hours.message}</div>}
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
        isOpen={!!deletingCourse}
        title="Delete Course"
        itemName={deletingCourse?.course_name || ''}
        isDeleting={deleteMutation.isPending}
        onClose={() => setDeletingCourse(null)}
        onConfirm={() => {
          if (deletingCourse) {
            deleteMutation.mutate(deletingCourse.course_code, {
              onSuccess: () => setDeletingCourse(null)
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
