import React, { ReactNode } from 'react';
import { LoadingSpinner } from '@/components/LoadingSpinner';
import './Management.css';

export interface Column<T> {
  header: string;
  accessor: keyof T | ((item: T) => ReactNode);
}

export interface ManagementPageProps<T> {
  title: string;
  description?: string;
  data: T[] | undefined;
  columns: Column<T>[];
  isLoading: boolean;
  error: Error | null;
  onAdd?: () => void;
  onEdit?: (item: T) => void;
  onDelete?: (item: T) => void;
  actions?: (item: T) => ReactNode;
  keyExtractor: (item: T) => string | number;
}

export function ManagementPage<T>({
  title,
  description,
  data,
  columns,
  isLoading,
  error,
  onAdd,
  onEdit,
  onDelete,
  actions,
  keyExtractor,
}: ManagementPageProps<T>) {
  if (isLoading) return <LoadingSpinner label={`Loading ${title}...`} />;
  if (error) return <div className="management-error-message">Error: {error.message}</div>;

  return (
    <div className="management-page">
      <header className="management-header">
        <div>
          <h1 className="management-title">{title}</h1>
          {description && <p className="management-description">{description}</p>}
        </div>
        {onAdd && (
          <button className="btn-primary" onClick={onAdd}>
            Add New
          </button>
        )}
      </header>

      <div className="table-container">
        <table className="management-table">
          <thead>
            <tr>
              {columns.map((col, idx) => (
                <th key={idx}>{col.header}</th>
              ))}
              {(onEdit || onDelete || actions) && <th>Actions</th>}
            </tr>
          </thead>
          <tbody>
            {!data || data.length === 0 ? (
              <tr>
                <td colSpan={columns.length + (onEdit || onDelete || actions ? 1 : 0)} className="text-center empty-state">
                  No records found.
                </td>
              </tr>
            ) : (
              data.map((item) => (
                <tr key={keyExtractor(item)}>
                  {columns.map((col, idx) => (
                    <td key={idx}>
                      {typeof col.accessor === 'function' ? col.accessor(item) : (item[col.accessor] as ReactNode)}
                    </td>
                  ))}
                  {(onEdit || onDelete || actions) && (
                    <td className="actions-cell">
                      {actions && actions(item)}
                      {onEdit && (
                        <button className="btn-outline" onClick={() => onEdit(item)}>
                          Edit
                        </button>
                      )}
                      {onDelete && (
                        <button className="btn-outline btn-danger" onClick={() => onDelete(item)}>
                          Delete
                        </button>
                      )}
                    </td>
                  )}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
