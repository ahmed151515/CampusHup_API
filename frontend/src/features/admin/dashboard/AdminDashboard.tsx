import React from 'react';
import { useNavigate } from 'react-router-dom';
import './AdminDashboard.css';

interface ModuleCard {
  title: string;
  description: string;
  path: string;
  icon: string;
}

const modules: ModuleCard[] = [
  {
    title: 'Departments',
    description: 'Manage academic departments and their associated courses.',
    path: '/admin/departments',
    icon: '🏢',
  },
  {
    title: 'Faculty',
    description: 'Manage faculty profiles, assignments, and access.',
    path: '/admin/faculty',
    icon: '👨‍🏫',
  },
  {
    title: 'Students',
    description: 'Manage student records, curricula, and perform GPA refreshes.',
    path: '/admin/students',
    icon: '🎓',
  },
  {
    title: 'Courses',
    description: 'Manage course catalog, prerequisites, and details.',
    path: '/admin/courses',
    icon: '📚',
  },
  {
    title: 'Curriculum',
    description: 'Design and organize academic programs via the drag-and-drop board.',
    path: '/admin/curriculum',
    icon: '🗺️',
  },
  {
    title: 'Course-Faculty',
    description: 'Assign faculty members to specific courses.',
    path: '/admin/course-faculty',
    icon: '🔗',
  },
];

export const AdminDashboard: React.FC = () => {
  const navigate = useNavigate();

  return (
    <div className="admin-dashboard">
      <header className="dashboard-header">
        <h1 className="dashboard-title">Admin Dashboard</h1>
        <p className="dashboard-subtitle">
          Select a module to manage academic records.
        </p>
      </header>

      <div className="module-grid">
        {modules.map((mod) => (
          <button
            key={mod.title}
            className="module-card"
            onClick={() => navigate(mod.path)}
          >
            <div className="module-icon">{mod.icon}</div>
            <div className="module-content">
              <h2 className="module-title">{mod.title}</h2>
              <p className="module-desc">{mod.description}</p>
            </div>
          </button>
        ))}
      </div>
    </div>
  );
};
