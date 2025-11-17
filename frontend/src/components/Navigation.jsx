import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { MapPin, Compass, Calendar, Ticket, User, LogOut } from 'lucide-react';

const Navigation = ({ user, onLogout }) => {
  const navigate = useNavigate();
  const location = useLocation();

  const navItems = [
    { path: '/now', icon: Compass, label: 'Now', testId: 'nav-now' },
    { path: '/planner', icon: Calendar, label: 'Planner', testId: 'nav-planner' },
    { path: '/events', icon: Ticket, label: 'Events', testId: 'nav-events' },
    { path: '/profile', icon: User, label: 'Profile', testId: 'nav-profile' }
  ];

  return (
    <nav className="sticky top-0 z-50 glass-card border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <div className="flex items-center gap-2 cursor-pointer" onClick={() => navigate('/')} data-testid="nav-logo">
            <MapPin className="w-8 h-8 text-blue-600" />
            <span className="text-xl font-bold gradient-text hidden sm:block">Stay Helper</span>
          </div>

          {/* Nav items */}
          <div className="flex items-center gap-2">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.path;
              return (
                <button
                  key={item.path}
                  data-testid={item.testId}
                  onClick={() => navigate(item.path)}
                  className={`flex items-center gap-2 px-4 py-2 rounded-xl font-medium ${
                    isActive
                      ? 'bg-blue-600 text-white'
                      : 'text-gray-600 hover:bg-gray-100'
                  }`}
                >
                  <Icon className="w-5 h-5" />
                  <span className="hidden md:inline">{item.label}</span>
                </button>
              );
            })}
            
            <button
              onClick={onLogout}
              data-testid="nav-logout"
              className="flex items-center gap-2 px-4 py-2 rounded-xl font-medium text-red-600 hover:bg-red-50 ml-2"
            >
              <LogOut className="w-5 h-5" />
              <span className="hidden md:inline">Logout</span>
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navigation;