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

const departmentSchema = z.object({
  code: z.string().min(1, 'Code is required').max(20, 'Max 20 characters'),
  name: z.string().min(1, 'Name is required').max(100, 'Max 100 characters'),
  description: z.string().optional(),
});

type Department = z.infer<typeof departmentSchema>;

export const DepartmentsPage: React.FC = () => {
  const navigate = useNavigate();
  const { useList, useCreate, useUpdate, useDelete } = useCrud<Department, Department>({
    queryKey: ['departments'],
    endpoint: '/api/v1/accounts/departments/',
    idField: 'code',
  });

  const { data: departments, isLoading, error } = useList();
  const createMutation = useCreate();
  const updateMutation = useUpdate();
  const deleteMutation = useDelete();

  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingDept, setEditingDept] = useState<Department | null>(null);
  const [deletingDept, setDeletingDept] = useState<Department | null>(null);

  const { register, handleSubmit, reset, formState: { errors } } = useForm<Department>({
    resolver: zodResolver(departmentSchema),
  });

  const openAdd = () => {
    setEditingDept(null);
    reset({ code: '', name: '', description: '' });
    setIsModalOpen(true);
  };

  const openEdit = (dept: Department) => {
    setEditingDept(dept);
    reset(dept);
    setIsModalOpen(true);
  };

  const onSubmit = (data: Department) => {
    if (editingDept) {
      updateMutation.mutate(
        { id: editingDept.code, data },
        { onSuccess: () => setIsModalOpen(false) }
      );
    } else {
      createMutation.mutate(data, { onSuccess: () => setIsModalOpen(false) });
    }
  };

  const columns: Column<Department>[] = [
    { header: 'Code', accessor: 'code' },
    { header: 'Name', accessor: 'name' },
    { header: 'Description', accessor: 'description' },
  ];

  return (
    <>
      <ManagementPage<Department>
        title="Departments"
        description="Manage academic departments."
        data={departments}
        columns={columns}
        isLoading={isLoading}
        error={error}
        keyExtractor={(item) => item.code}
        onAdd={openAdd}
        onEdit={openEdit}
        onDelete={setDeletingDept}
        actions={(dept) => (
          <button className="btn-outline" onClick={() => navigate(`/admin/departments/${dept.code}`)}>
            View Details
          </button>
        )}
      />

      <ManagementFormModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title={editingDept ? 'Edit Department' : 'Add Department'}
      >
        <form onSubmit={handleSubmit(onSubmit)}>
          <div className="form-group">
            <label>Code</label>
            <input className="form-control" {...register('code')} disabled={!!editingDept} />
            {errors.code && <div className="form-error">{errors.code.message}</div>}
          </div>
          <div className="form-group">
            <label>Name</label>
            <input className="form-control" {...register('name')} />
            {errors.name && <div className="form-error">{errors.name.message}</div>}
          </div>
          <div className="form-group">
            <label>Description</label>
            <textarea className="form-control" {...register('description')} rows={3} />
            {errors.description && <div className="form-error">{errors.description.message}</div>}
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
        isOpen={!!deletingDept}
        title="Delete Department"
        itemName={deletingDept?.name || ''}
        isDeleting={deleteMutation.isPending}
        onClose={() => setDeletingDept(null)}
        onConfirm={() => {
          if (deletingDept) {
            deleteMutation.mutate(deletingDept.code, {
              onSuccess: () => setDeletingDept(null)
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
