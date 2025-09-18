import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { 
  LayoutDashboard, 
  Users, 
  FileText, 
  User,
  LogOut, 
  Zap
} from 'lucide-react';

function Layout({ children }) {
  const { user, logout } = useAuth();
  const location = useLocation();

  const navigation = [
    { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
    { name: 'Accounts', href: '/accounts', icon: Users },
    { name: 'Reports', href: '/reports', icon: FileText },
    { name: 'Profile', href: '/profile', icon: User },
  ];

  const isActive = (path) => location.pathname === path;

  return (
    <div style={{ display: 'flex', minHeight: '100vh' }}>
      {/* Sidebar */}
      <div style={{
        width: '300px',
        background: 'linear-gradient(180deg, rgba(26, 42, 58, 0.95) 0%, rgba(42, 58, 74, 0.95) 100%)',
        backdropFilter: 'blur(20px)',
        borderRight: '1px solid rgba(87, 195, 255, 0.1)',
        display: 'flex',
        flexDirection: 'column',
        padding: '24px'
      }}>
        {/* Logo */}
        <div style={{ 
          display: 'flex', 
          alignItems: 'center', 
          gap: '16px', 
          marginBottom: '40px' 
        }}>
          <Zap style={{ color: '#57C3FF', width: '36px', height: '36px' }} />
          <span style={{ 
            fontSize: '28px', 
            fontWeight: '900',
            background: 'linear-gradient(135deg, #57C3FF 0%, #7851EC 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            textTransform: 'lowercase'
          }}>
            weavers
          </span>
        </div>

        {/* Navigation */}
        <nav style={{ flex: 1 }}>
          {navigation.map((item) => (
            <Link 
              key={item.name} 
              to={item.href} 
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '16px',
                padding: '16px 24px',
                margin: '4px 0',
                color: isActive(item.href) ? '#57C3FF' : 'rgba(255, 255, 255, 0.7)',
                textDecoration: 'none',
                borderRadius: '12px',
                background: isActive(item.href) 
                  ? 'linear-gradient(135deg, rgba(87, 195, 255, 0.2) 0%, rgba(120, 81, 236, 0.2) 100%)' 
                  : 'transparent',
                border: isActive(item.href) ? '1px solid rgba(87, 195, 255, 0.3)' : '1px solid transparent',
                transition: 'all 0.3s ease'
              }}
            >
              <item.icon size={20} />
              <span>{item.name}</span>
            </Link>
          ))}
        </nav>

        {/* User Info */}
        {user && (
          <div style={{ marginTop: 'auto', paddingTop: '24px', borderTop: '1px solid rgba(255, 255, 255, 0.1)' }}>
            <div style={{ marginBottom: '16px', color: 'rgba(255, 255, 255, 0.9)' }}>
              <div style={{ fontWeight: '600' }}>{user.full_name}</div>
              <div style={{ fontSize: '12px', color: 'rgba(255, 255, 255, 0.6)' }}>{user.email}</div>
            </div>
            <button 
              onClick={logout}
              style={{
                width: '100%',
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                padding: '12px 16px',
                background: 'transparent',
                border: '1px solid #dc3545',
                borderRadius: '8px',
                color: '#dc3545',
                cursor: 'pointer',
                fontSize: '14px'
              }}
            >
              <LogOut size={16} />
              Logout
            </button>
          </div>
        )}
      </div>

      {/* Main Content */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        {/* Top Bar */}
        <div style={{
          background: 'linear-gradient(135deg, rgba(26, 42, 58, 0.8) 0%, rgba(42, 58, 74, 0.8) 100%)',
          backdropFilter: 'blur(20px)',
          borderBottom: '1px solid rgba(87, 195, 255, 0.1)',
          padding: '16px 24px'
        }}>
          <h1 style={{ 
            margin: 0,
            fontSize: '22px',
            fontWeight: '700',
            background: 'linear-gradient(135deg, #ffffff 0%, #57C3FF 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent'
          }}>
            WeaversNodes
          </h1>
        </div>

        {/* Page Content */}
        <div style={{ flex: 1, padding: '24px', overflow: 'auto' }}>
          {children}
        </div>
      </div>
    </div>
  );
}

export default Layout;