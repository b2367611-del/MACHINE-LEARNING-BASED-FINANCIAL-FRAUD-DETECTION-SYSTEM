import React from 'react';
import { Link, useLocation } from 'react-router-dom';

const Sidebar: React.FC = () => {
  const location = useLocation();

  const navigation = [
    { name: 'Dashboard', href: '/dashboard', icon: '📊' },
    { name: 'Upload Transactions', href: '/upload', icon: '📁' },
    { name: 'ML Training', href: '/ml-training', icon: '🤖' },
    { name: 'Fraud Prediction', href: '/fraud-prediction', icon: '🔍' },
    { name: 'Transactions', href: '/transactions', icon: '💳' },
    { name: 'Fraud Alerts', href: '/fraud-alerts', icon: '🚨' },
    { name: 'Reports', href: '/reports', icon: '📋' }
  ];

  return (
    <div className="fixed inset-y-0 left-0 z-20 w-64 bg-white shadow-lg border-r border-gray-200 pt-16">
      <nav className="h-full flex flex-col">
        <div className="flex-1 px-4 py-6 space-y-2">
          {navigation.map((item) => {
            const isActive = location.pathname === item.href;
            
            return (
              <Link
                key={item.name}
                to={item.href}
                className={`
                  flex items-center px-4 py-3 text-sm font-medium rounded-lg transition-colors duration-200
                  ${
                    isActive
                      ? 'bg-primary-50 text-primary-700 border-r-4 border-primary-500'
                      : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                  }
                `}
              >
                <span className="mr-3 text-lg">{item.icon}</span>
                {item.name}
              </Link>
            );
          })}
        </div>
        
        <div className="px-4 py-4 border-t border-gray-200">
          <p className="text-xs text-gray-500">
            Banking Fraud Detection System v1.0
          </p>
        </div>
      </nav>
    </div>
  );
};

export default Sidebar;