import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  FolderKanban,
  TrendingUp,
  Target,
  Settings,
  LogOut,
  Activity,
  Award
} from 'lucide-react';

interface LayoutProps {
  children: React.ReactNode;
}

const Layout: React.FC<LayoutProps> = ({ children }) => {
  const location = useLocation();
  const isActive = (path: string) => location.pathname === path;

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    window.location.href = '/login';
  };

  return (
    <div className="confluence-app">
      <aside className="confluence-sidebar">
        <div className="confluence-sidebar-header">
          <Link to="/" className="confluence-sidebar-logo">
            <Activity size={24} />
            <span>Signal SEO</span>
          </Link>
        </div>

        <nav className="confluence-sidebar-nav">
          <Link
            to="/"
            className={`confluence-sidebar-item ${isActive('/') ? 'active' : ''}`}
          >
            <LayoutDashboard size={20} />
            <span>Dashboard</span>
          </Link>

          <Link
            to="/projects"
            className={`confluence-sidebar-item ${isActive('/projects') ? 'active' : ''}`}
          >
            <FolderKanban size={20} />
            <span>Projects</span>
          </Link>

          <Link
            to="/trends"
            className={`confluence-sidebar-item ${isActive('/trends') || location.pathname.startsWith('/trends') ? 'active' : ''}`}
          >
            <TrendingUp size={20} />
            <span>Trend Analysis</span>
          </Link>

          <Link
            to="/strategy"
            className={`confluence-sidebar-item ${isActive('/strategy') || location.pathname.startsWith('/strategy') ? 'active' : ''}`}
          >
            <Target size={20} />
            <span>Strategy</span>
          </Link>

          <Link
            to="/seo-insights"
            className={`confluence-sidebar-item ${isActive('/seo-insights') || location.pathname.startsWith('/seo-insights') ? 'active' : ''}`}
          >
            <Award size={20} />
            <span>SEO Insights</span>
            <span style={{
              marginLeft: 'auto',
              fontSize: '12px',
              padding: '2px 6px',
              backgroundColor: '#FFAB00',
              color: 'white',
              borderRadius: '8px',
              fontWeight: '600'
            }}>💎</span>
          </Link>

          <Link
            to="/settings"
            className={`confluence-sidebar-item ${isActive('/settings') ? 'active' : ''}`}
          >
            <Settings size={20} />
            <span>Settings</span>
          </Link>

          <div
            className="confluence-sidebar-item"
            onClick={handleLogout}
            style={{ marginTop: 'auto' }}
          >
            <LogOut size={20} />
            <span>Logout</span>
          </div>
        </nav>
      </aside>

      <main className="confluence-main">
        {children}
      </main>
    </div>
  );
};

export default Layout;