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

const curriculumSchema = z.object({
  name: z.string().min(1, 'Name is required').max(255),
  department: z.string().min(1, 'Department is required'),
  catalog_year: z.number().int().min(2000),
  graduation_min_credits: z.number().int().min(0),
  max_credits_per_semester: z.number().int().min(0),
  max_credits_per_summer: z.number().int().min(0),
  is_active: z.boolean().optional(),
});

type Curriculum = z.infer<typeof curriculumSchema> & { id: number };

export const CurriculumListPage: React.FC = () => {
  const navigate = useNavigate();
  const { useList, useCreate, useUpdate, useDelete } = useCrud<Curriculum, z.infer<typeof curriculumSchema>>({
    queryKey: ['curricula'],
    endpoint: '/api/v1/courses/curriculum/',
    idField: 'id',
  });

  const { data: curricula, isLoading, error } = useList();
  const createMutation = useCreate();
  const updateMutation = useUpdate();
  const deleteMutation = useDelete();

  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingCurriculum, setEditingCurriculum] = useState<Curriculum | null>(null);
  const [deletingCurriculum, setDeletingCurriculum] = useState<Curriculum | null>(null);

  const { register, handleSubmit, reset, formState: { errors } } = useForm<z.infer<typeof curriculumSchema>>({
    resolver: zodResolver(curriculumSchema),
  });

  const openAdd = () => {
    setEditingCurriculum(null);
    reset({ 
      name: '', 
      department: '', 
      catalog_year: new Date().getFullYear(),
      graduation_min_credits: 120,
      max_credits_per_semester: 18,
      max_credits_per_summer: 9,
      is_active: true
    });
    setIsModalOpen(true);
  };

  const openEdit = (curriculum: Curriculum) => {
    setEditingCurriculum(curriculum);
    reset({
      name: curriculum.name,
      department: curriculum.department,
      catalog_year: curriculum.catalog_year,
      graduation_min_credits: curriculum.graduation_min_credits,
      max_credits_per_semester: curriculum.max_credits_per_semester,
      max_credits_per_summer: curriculum.max_credits_per_summer,
      is_active: curriculum.is_active ?? true,
    });
    setIsModalOpen(true);
  };

  const onSubmit = (data: z.infer<typeof curriculumSchema>) => {
    if (editingCurriculum) {
      updateMutation.mutate(
        { id: editingCurriculum.id.toString(), data },
        { onSuccess: () => setIsModalOpen(false) }
      );
    } else {
      createMutation.mutate(data, { onSuccess: () => setIsModalOpen(false) });
    }
  };

  const columns: Column<Curriculum>[] = [
    { header: 'Name', accessor: 'name' },
    { header: 'Department', accessor: 'department' },
    { header: 'Catalog Year', accessor: 'catalog_year' },
    { header: 'Min Credits', accessor: 'graduation_min_credits' },
    { header: 'Active', accessor: (item) => (item.is_active ? 'Yes' : 'No') },
  ];

  return (
    <>
      <ManagementPage<Curriculum>
        title="Curricula"
        description="Manage academic curricula."
        data={curricula}
        columns={columns}
        isLoading={isLoading}
        error={error}
        keyExtractor={(item) => item.id.toString()}
        onAdd={openAdd}
        onEdit={openEdit}
        onDelete={setDeletingCurriculum}
        actions={(curriculum) => (
          <button className="btn-outline" onClick={() => navigate(`/admin/curriculum/${curriculum.id}`)}>
            View Board
          </button>
        )}
      />

      <ManagementFormModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title={editingCurriculum ? 'Edit Curriculum' : 'Add Curriculum'}
      >
        <form onSubmit={handleSubmit(onSubmit)}>
          <div className="form-group">
            <label>Name</label>
            <input className="form-control" {...register('name')} />
            {errors.name && <div className="form-error">{errors.name.message}</div>}
          </div>
          <div className="form-group">
            <label>Department Code</label>
            <input className="form-control" {...register('department')} />
            {errors.department && <div className="form-error">{errors.department.message}</div>}
          </div>
          <div className="form-group" style={{ display: 'flex', gap: '16px' }}>
            <div style={{ flex: 1 }}>
              <label>Catalog Year</label>
              <input type="number" className="form-control" {...register('catalog_year', { valueAsNumber: true })} />
              {errors.catalog_year && <div className="form-error">{errors.catalog_year.message}</div>}
            </div>
            <div style={{ flex: 1 }}>
              <label>Min Credits (Graduation)</label>
              <input type="number" className="form-control" {...register('graduation_min_credits', { valueAsNumber: true })} />
              {errors.graduation_min_credits && <div className="form-error">{errors.graduation_min_credits.message}</div>}
            </div>
          </div>
          <div className="form-group" style={{ display: 'flex', gap: '16px' }}>
            <div style={{ flex: 1 }}>
              <label>Max Credits/Semester</label>
              <input type="number" className="form-control" {...register('max_credits_per_semester', { valueAsNumber: true })} />
              {errors.max_credits_per_semester && <div className="form-error">{errors.max_credits_per_semester.message}</div>}
            </div>
            <div style={{ flex: 1 }}>
              <label>Max Credits/Summer</label>
              <input type="number" className="form-control" {...register('max_credits_per_summer', { valueAsNumber: true })} />
              {errors.max_credits_per_summer && <div className="form-error">{errors.max_credits_per_summer.message}</div>}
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
        isOpen={!!deletingCurriculum}
        title="Delete Curriculum"
        itemName={deletingCurriculum?.name || ''}
        isDeleting={deleteMutation.isPending}
        onClose={() => setDeletingCurriculum(null)}
        onConfirm={() => {
          if (deletingCurriculum) {
            deleteMutation.mutate(deletingCurriculum.id.toString(), {
              onSuccess: () => setDeletingCurriculum(null)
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
