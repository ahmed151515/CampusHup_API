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

const facultySchema = z.object({
  college_id: z.string().min(1, 'College ID is required').max(30, 'Max 30 characters'),
  first_name: z.string().min(1, 'First name is required').max(150, 'Max 150 characters'),
  last_name: z.string().min(1, 'Last name is required').max(150, 'Max 150 characters'),
  email: z.string().email('Invalid email address').max(254, 'Max 254 characters'),
  department: z.string().optional().nullable(),
});

type Faculty = z.infer<typeof facultySchema>;

export const FacultyPage: React.FC = () => {
  const navigate = useNavigate();
  const { useList, useCreate, useUpdate, useDelete } = useCrud<Faculty, Faculty>({
    queryKey: ['faculty'],
    endpoint: '/api/v1/accounts/faculty/',
    idField: 'college_id',
  });

  const { data: facultyList, isLoading, error } = useList();
  const createMutation = useCreate();
  const updateMutation = useUpdate();
  const deleteMutation = useDelete();

  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingFaculty, setEditingFaculty] = useState<Faculty | null>(null);
  const [deletingFaculty, setDeletingFaculty] = useState<Faculty | null>(null);

  const { register, handleSubmit, reset, formState: { errors } } = useForm<Faculty>({
    resolver: zodResolver(facultySchema),
  });

  const openAdd = () => {
    setEditingFaculty(null);
    reset({ college_id: '', first_name: '', last_name: '', email: '', department: '' });
    setIsModalOpen(true);
  };

  const openEdit = (fac: Faculty) => {
    setEditingFaculty(fac);
    reset(fac);
    setIsModalOpen(true);
  };

  const onSubmit = (data: Faculty) => {
    if (editingFaculty) {
      updateMutation.mutate(
        { id: editingFaculty.college_id, data },
        { onSuccess: () => setIsModalOpen(false) }
      );
    } else {
      createMutation.mutate(data, { onSuccess: () => setIsModalOpen(false) });
    }
  };

  const columns: Column<Faculty>[] = [
    { header: 'College ID', accessor: 'college_id' },
    { header: 'Name', accessor: (item) => `${item.first_name} ${item.last_name}` },
    { header: 'Email', accessor: 'email' },
    { header: 'Department', accessor: 'department' },
  ];

  return (
    <>
      <ManagementPage<Faculty>
        title="Faculty Members"
        description="Manage faculty profiles and access."
        data={facultyList}
        columns={columns}
        isLoading={isLoading}
        error={error}
        keyExtractor={(item) => item.college_id}
        onAdd={openAdd}
        onEdit={openEdit}
        onDelete={setDeletingFaculty}
        actions={(fac) => (
          <button className="btn-outline" onClick={() => navigate(`/admin/faculty/${fac.college_id}`)}>
            View Details
          </button>
        )}
      />

      <ManagementFormModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title={editingFaculty ? 'Edit Faculty Member' : 'Add Faculty Member'}
      >
        <form onSubmit={handleSubmit(onSubmit)}>
          <div className="form-group">
            <label>College ID</label>
            <input className="form-control" {...register('college_id')} disabled={!!editingFaculty} />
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
        isOpen={!!deletingFaculty}
        title="Delete Faculty Member"
        itemName={deletingFaculty ? `${deletingFaculty.first_name} ${deletingFaculty.last_name}` : ''}
        isDeleting={deleteMutation.isPending}
        onClose={() => setDeletingFaculty(null)}
        onConfirm={() => {
          if (deletingFaculty) {
            deleteMutation.mutate(deletingFaculty.college_id, {
              onSuccess: () => setDeletingFaculty(null)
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
