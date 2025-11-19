import React from 'react';import React from 'react';

import { Outlet } from 'react-router-dom';import { Outlet, Navigate } from 'react-router-dom';

import Navbar from './Navbar';import { useAuth } from '../contexts/AuthContext';

import Sidebar from './Sidebar';import Navbar from './Navbar';

import Sidebar from './Sidebar';

const Layout: React.FC = () => {

  return (const Layout: React.FC = () => {

    <div className="min-h-screen bg-gray-50">  const { isAuthenticated, isLoading } = useAuth();

      <Navbar />

      <div className="flex">  if (isLoading) {

        <Sidebar />    return (

        <main className="flex-1 p-6">      <div className="min-h-screen flex items-center justify-center bg-gray-50">

          <Outlet />        <div className="loading-spinner"></div>

        </main>      </div>

      </div>    );

    </div>  }

  );

};  if (!isAuthenticated) {

    return <Navigate to="/login" replace />;

export default Layout;  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 ml-64 p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
};

export default Layout;