import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '@/lib/apiClient';

export interface CrudConfig<T, TCreate, TUpdate> {
  queryKey: string[];
  endpoint: string;
  idField?: keyof T; // e.g., 'code' or 'college_id' or 'id'
}

export function useCrud<T, TCreate, TUpdate = Partial<TCreate>>(
  config: CrudConfig<T, TCreate, TUpdate>
) {
  const queryClient = useQueryClient();
  const { queryKey, endpoint } = config;
  const idField = (config.idField || 'id') as keyof T;

  // 1. Fetch List
  const useList = (params?: Record<string, any>) => {
    return useQuery<T[]>({
      queryKey: [...queryKey, 'list', params],
      queryFn: async () => {
        const res = await apiClient.get<T[]>(endpoint, { params });
        return res.data;
      },
    });
  };

  // 2. Fetch Single Record
  const useDetail = (id: string | number | undefined) => {
    return useQuery<T>({
      queryKey: [...queryKey, 'detail', id],
      queryFn: async () => {
        const res = await apiClient.get<T>(`${endpoint}${id}/`);
        return res.data;
      },
      enabled: !!id,
    });
  };

  // 3. Create Record
  const useCreate = () => {
    return useMutation<T, Error, TCreate>({
      mutationFn: async (data: TCreate) => {
        const res = await apiClient.post<T>(endpoint, data);
        return res.data;
      },
      onSuccess: () => {
        queryClient.invalidateQueries({ queryKey });
      },
    });
  };

  // 4. Update Record (PATCH by default)
  const useUpdate = () => {
    return useMutation<T, Error, { id: string | number; data: TUpdate }>({
      mutationFn: async ({ id, data }) => {
        const res = await apiClient.patch<T>(`${endpoint}${id}/`, data);
        return res.data;
      },
      onSuccess: (_, { id }) => {
        queryClient.invalidateQueries({ queryKey });
        queryClient.invalidateQueries({ queryKey: [...queryKey, 'detail', id] });
      },
    });
  };

  // 5. Delete Record
  const useDelete = () => {
    return useMutation<void, Error, string | number>({
      mutationFn: async (id) => {
        await apiClient.delete(`${endpoint}${id}/`);
      },
      onSuccess: (_, id) => {
        queryClient.invalidateQueries({ queryKey });
        // Optional: remove detail cache
        queryClient.removeQueries({ queryKey: [...queryKey, 'detail', id] });
      },
    });
  };

  return {
    useList,
    useDetail,
    useCreate,
    useUpdate,
    useDelete,
  };
}
