import React from 'react';
import { Outlet } from 'react-router-dom';
import { NavBar } from '@/components/NavBar';

export const AppLayout: React.FC = () => (
  <>
    <NavBar />
    <main style={{ minHeight: 'calc(100vh - 56px)' }}>
      <Outlet />
    </main>
  </>
);
