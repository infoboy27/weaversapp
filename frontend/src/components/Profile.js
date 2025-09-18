import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { User, Mail, Lock, Save } from 'lucide-react';
import toast from 'react-hot-toast';

function Profile() {
  const { user, updateProfile, changePassword } = useAuth();
  const [loading, setLoading] = useState(false);
  const [profileData, setProfileData] = useState({
    full_name: user?.full_name || '',
    email: user?.email || ''
  });
  const [passwordData, setPasswordData] = useState({
    current_password: '',
    new_password: '',
    confirm_password: ''
  });

  const handleProfileSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    const success = await updateProfile(profileData);
    if (success) {
      toast.success('Profile updated successfully');
    }
    
    setLoading(false);
  };

  const handlePasswordSubmit = async (e) => {
    e.preventDefault();
    
    if (passwordData.new_password !== passwordData.confirm_password) {
      toast.error('New passwords do not match');
      return;
    }
    
    setLoading(true);
    
    const success = await changePassword({
      current_password: passwordData.current_password,
      new_password: passwordData.new_password
    });
    
    if (success) {
      setPasswordData({
        current_password: '',
        new_password: '',
        confirm_password: ''
      });
    }
    
    setLoading(false);
  };

  return (
    <div>
      <div style={{ marginBottom: '32px' }}>
        <h1 style={{ 
          fontSize: '32px', 
          fontWeight: '700', 
          color: '#ffffff', 
          marginBottom: '8px' 
        }}>
          Profile Settings
        </h1>
        <p style={{ color: 'rgba(255, 255, 255, 0.7)' }}>
          Manage your account information and security settings
        </p>
      </div>

      <div style={{ display: 'grid', gap: '32px', maxWidth: '800px' }}>
        {/* Profile Information */}
        <div className="card">
          <h3 style={{ 
            color: '#ffffff', 
            marginBottom: '24px',
            display: 'flex',
            alignItems: 'center',
            gap: '12px'
          }}>
            <User size={20} />
            Profile Information
          </h3>
          
          <form onSubmit={handleProfileSubmit}>
            <div className="form-group">
              <label className="form-label">Full Name</label>
              <input
                type="text"
                value={profileData.full_name}
                onChange={(e) => setProfileData({...profileData, full_name: e.target.value})}
                className="form-input"
                placeholder="Enter your full name"
              />
            </div>
            
            <div className="form-group">
              <label className="form-label">Email Address</label>
              <input
                type="email"
                value={profileData.email}
                onChange={(e) => setProfileData({...profileData, email: e.target.value})}
                className="form-input"
                placeholder="Enter your email"
              />
            </div>
            
            <button type="submit" className="btn btn-primary" disabled={loading}>
              <Save size={16} />
              Update Profile
            </button>
          </form>
        </div>

        {/* Change Password */}
        <div className="card">
          <h3 style={{ 
            color: '#ffffff', 
            marginBottom: '24px',
            display: 'flex',
            alignItems: 'center',
            gap: '12px'
          }}>
            <Lock size={20} />
            Change Password
          </h3>
          
          <form onSubmit={handlePasswordSubmit}>
            <div className="form-group">
              <label className="form-label">Current Password</label>
              <input
                type="password"
                value={passwordData.current_password}
                onChange={(e) => setPasswordData({...passwordData, current_password: e.target.value})}
                className="form-input"
                placeholder="Enter current password"
              />
            </div>
            
            <div className="form-group">
              <label className="form-label">New Password</label>
              <input
                type="password"
                value={passwordData.new_password}
                onChange={(e) => setPasswordData({...passwordData, new_password: e.target.value})}
                className="form-input"
                placeholder="Enter new password"
              />
            </div>
            
            <div className="form-group">
              <label className="form-label">Confirm New Password</label>
              <input
                type="password"
                value={passwordData.confirm_password}
                onChange={(e) => setPasswordData({...passwordData, confirm_password: e.target.value})}
                className="form-input"
                placeholder="Confirm new password"
              />
            </div>
            
            <button type="submit" className="btn btn-primary" disabled={loading}>
              <Lock size={16} />
              Change Password
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

export default Profile;


