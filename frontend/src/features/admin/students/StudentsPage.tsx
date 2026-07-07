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

const studentSchema = z.object({
  college_id: z.string().min(1, 'College ID is required').max(30, 'Max 30 characters'),
  first_name: z.string().min(1, 'First name is required').max(150, 'Max 150 characters'),
  last_name: z.string().min(1, 'Last name is required').max(150, 'Max 150 characters'),
  email: z.string().email('Invalid email address').max(254, 'Max 254 characters'),
  department: z.string().optional().nullable(),
  student_profile: z.object({
    join_date_year: z.coerce.number().min(2000, 'Invalid year').max(2100, 'Invalid year'),
  }),
});

// We intersect with the readonly fields we get from the backend
type Student = z.infer<typeof studentSchema> & {
  student_profile: { gpa?: string; curriculum?: number | null; join_date_year: number };
};

export const StudentsPage: React.FC = () => {
  const navigate = useNavigate();
  const { useList, useCreate, useUpdate, useDelete } = useCrud<Student, z.infer<typeof studentSchema>>({
    queryKey: ['students'],
    endpoint: '/api/v1/accounts/students/',
    idField: 'college_id',
  });

  const { data: studentList, isLoading, error } = useList();
  const createMutation = useCreate();
  const updateMutation = useUpdate();
  const deleteMutation = useDelete();

  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingStudent, setEditingStudent] = useState<Student | null>(null);
  const [deletingStudent, setDeletingStudent] = useState<Student | null>(null);

  const { register, handleSubmit, reset, formState: { errors } } = useForm<z.infer<typeof studentSchema>>({
    resolver: zodResolver(studentSchema),
  });

  const openAdd = () => {
    setEditingStudent(null);
    reset({ 
      college_id: '', 
      first_name: '', 
      last_name: '', 
      email: '', 
      department: '',
      student_profile: { join_date_year: new Date().getFullYear() }
    });
    setIsModalOpen(true);
  };

  const openEdit = (stu: Student) => {
    setEditingStudent(stu);
    reset({
      college_id: stu.college_id,
      first_name: stu.first_name,
      last_name: stu.last_name,
      email: stu.email,
      department: stu.department,
      student_profile: { join_date_year: stu.student_profile.join_date_year }
    });
    setIsModalOpen(true);
  };

  const onSubmit = (data: z.infer<typeof studentSchema>) => {
    if (editingStudent) {
      updateMutation.mutate(
        { id: editingStudent.college_id, data },
        { onSuccess: () => setIsModalOpen(false) }
      );
    } else {
      createMutation.mutate(data, { onSuccess: () => setIsModalOpen(false) });
    }
  };

  const columns: Column<Student>[] = [
    { header: 'College ID', accessor: 'college_id' },
    { header: 'Name', accessor: (item) => `${item.first_name} ${item.last_name}` },
    { header: 'Email', accessor: 'email' },
    { header: 'Department', accessor: 'department' },
    { header: 'Join Year', accessor: (item) => item.student_profile?.join_date_year },
    { header: 'GPA', accessor: (item) => item.student_profile?.gpa || 'N/A' },
  ];

  return (
    <>
      <ManagementPage<Student>
        title="Students"
        description="Manage student records."
        data={studentList}
        columns={columns}
        isLoading={isLoading}
        error={error}
        keyExtractor={(item) => item.college_id}
        onAdd={openAdd}
        onEdit={openEdit}
        onDelete={setDeletingStudent}
        actions={(stu) => (
          <button className="btn-outline" onClick={() => navigate(`/admin/students/${stu.college_id}`)}>
            View Details
          </button>
        )}
      />

      <ManagementFormModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title={editingStudent ? 'Edit Student' : 'Add Student'}
      >
        <form onSubmit={handleSubmit(onSubmit)}>
          <div className="form-group">
            <label>College ID</label>
            <input className="form-control" {...register('college_id')} disabled={!!editingStudent} />
            {errors.college_id && <div className="form-error">{errors.college_id.message}</div>}
          </div>
          <div className="form-group" style={{ display: 'flex', gap: '16px' }}>
            <div style={{ flex: 1 }}>
              <label>First Name</label>
              <input className="form-control" {...register('first_name')} />
              {errors.first_name && <div className="form-error">{errors.first_name.message}</div>}
            </div>
            <div style={{ flex: 1 }}>
              <label>Last Name</label>
              <input className="form-control" {...register('last_name')} />
              {errors.last_name && <div className="form-error">{errors.last_name.message}</div>}
            </div>
          </div>
          <div className="form-group">
            <label>Email</label>
            <input className="form-control" type="email" {...register('email')} />
            {errors.email && <div className="form-error">{errors.email.message}</div>}
          </div>
          <div className="form-group">
            <label>Department Code</label>
            <input className="form-control" {...register('department')} />
            {errors.department && <div className="form-error">{errors.department.message}</div>}
          </div>
          <div className="form-group">
            <label>Join Year</label>
            <input className="form-control" type="number" {...register('student_profile.join_date_year')} />
            {errors.student_profile?.join_date_year && <div className="form-error">{errors.student_profile.join_date_year.message}</div>}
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
        isOpen={!!deletingStudent}
        title="Delete Student"
        itemName={deletingStudent ? `${deletingStudent.first_name} ${deletingStudent.last_name}` : ''}
        isDeleting={deleteMutation.isPending}
        onClose={() => setDeletingStudent(null)}
        onConfirm={() => {
          if (deletingStudent) {
            deleteMutation.mutate(deletingStudent.college_id, {
              onSuccess: () => setDeletingStudent(null)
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
