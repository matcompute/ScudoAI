import React from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const navItems = [
    { path: '/', icon: '📊', label: 'Dashboard' },
    { path: '/models', icon: '🤖', label: 'AI Models' },
  ];

  const analysisItems = [
    { path: '/models', icon: '⚖️', label: 'Risk Assessment' },
    { path: '/models', icon: '🔍', label: 'Bias Detection' },
    { path: '/models', icon: '🔬', label: 'Explainability' },
    { path: '/models', icon: '📈', label: 'Drift Monitor' },
    { path: '/models', icon: '📋', label: 'Compliance' },
    { path: '/models', icon: '👁️', label: 'Oversight Log' },
  ];

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="sidebar-logo">S</div>
          <div>
            <div className="sidebar-title">ScudoAI</div>
            <div className="sidebar-subtitle">EU AI Governance</div>
          </div>
        </div>

        <nav className="sidebar-nav">
          <div className="sidebar-section-label">Main</div>
          {navItems.map((item) => (
            <NavLink
              key={item.path + item.label}
              to={item.path}
              end={item.path === '/'}
              className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.label}
            </NavLink>
          ))}

          <div className="sidebar-section-label">Analysis</div>
          {analysisItems.map((item, i) => (
            <NavLink
              key={i}
              to={item.path}
              className="nav-item"
            >
              <span className="nav-icon">{item.icon}</span>
              {item.label}
            </NavLink>
          ))}

          <div style={{ flex: 1 }} />

          <div className="sidebar-section-label">Account</div>
          <div className="nav-item" style={{ cursor: 'default', opacity: 0.8 }}>
            <span className="nav-icon">👤</span>
            <span style={{ fontSize: 13 }}>{user?.full_name}</span>
          </div>
          <div className="nav-item" onClick={handleLogout} style={{ color: 'var(--accent-danger)' }}>
            <span className="nav-icon">🚪</span>
            Logout
          </div>
        </nav>
      </aside>

      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}
