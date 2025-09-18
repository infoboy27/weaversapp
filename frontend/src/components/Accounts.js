import React, { useState, useEffect } from 'react';
import { accountsAPI } from '../services/api';
import { Plus, Trash2, Edit, X } from 'lucide-react';
import toast from 'react-hot-toast';
import './Accounts.css';

function Accounts() {
  const [accounts, setAccounts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingAccount, setEditingAccount] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    address: '',
    description: ''
  });
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    fetchAccounts();
  }, []);

  const fetchAccounts = async () => {
    try {
      const data = await accountsAPI.getAll();
      setAccounts(data);
    } catch (error) {
      console.error('Error fetching accounts:', error);
      toast.error('Failed to load accounts');
    } finally {
      setLoading(false);
    }
  };

  const handleAddAccount = () => {
    setEditingAccount(null);
    setFormData({ name: '', address: '', description: '' });
    setShowModal(true);
  };

  const handleEditAccount = (account) => {
    setEditingAccount(account);
    setFormData({ 
      name: account.name, 
      address: account.address, 
      description: account.description || '' 
    });
    setShowModal(true);
  };

  const handleDeleteAccount = async (accountId, accountName) => {
    if (!window.confirm(`Are you sure you want to delete the account "${accountName}"?`)) {
      return;
    }

    try {
      await accountsAPI.delete(accountId);
      toast.success('Account deleted successfully');
      fetchAccounts();
    } catch (error) {
      console.error('Error deleting account:', error);
      toast.error('Failed to delete account');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);

    try {
      // Validate POKT address format
      if (!formData.address.startsWith('pokt1')) {
        toast.error('POKT address must start with "pokt1"');
        setSubmitting(false);
        return;
      }

      if (formData.address.length !== 43) {
        toast.error('POKT address must be exactly 43 characters long');
        setSubmitting(false);
        return;
      }

      const accountData = {
        name: formData.name.trim(),
        address: formData.address.trim(),
        description: formData.description.trim() || undefined
      };

      console.log('Submitting account data:', accountData);

      if (editingAccount) {
        await accountsAPI.update(editingAccount.id, accountData);
        toast.success('Account updated successfully');
      } else {
        await accountsAPI.create(accountData);
        toast.success('Account added successfully');
      }
      
      setShowModal(false);
      fetchAccounts();
    } catch (error) {
      console.error('Error saving account:', error);
      
      // Handle validation errors
      if (error.response?.status === 422 && error.response?.data?.detail) {
        const details = error.response.data.detail;
        if (Array.isArray(details)) {
          details.forEach(detail => {
            toast.error(`${detail.loc[detail.loc.length - 1]}: ${detail.msg}`);
          });
        } else {
          toast.error(details);
        }
      } else {
        toast.error(error.response?.data?.detail || 'Failed to save account');
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  if (loading) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        height: '400px' 
      }}>
        <div className="spinner-lg"></div>
      </div>
    );
  }

  return (
    <div className="accounts-container">
      <div className="accounts-header">
        <div className="accounts-title">
          <h1>Account Management</h1>
          <p>Manage your Pocket Network accounts</p>
        </div>
        <button className="btn btn-primary" onClick={handleAddAccount}>
          <Plus size={16} />
          Add Account
        </button>
      </div>

      {accounts.length === 0 ? (
        <div className="empty-state">
          <h3>No accounts yet</h3>
          <p>Add your first Pocket Network account to get started</p>
        </div>
      ) : (
        <div className="accounts-grid">
          {accounts.map((account) => (
            <div key={account.id} className="account-card">
              <div className="account-header">
                <div className="account-info">
                  <h3 className="account-name">{account.name}</h3>
                  <p className="account-address">{account.address}</p>
                </div>
                <div className="account-actions">
                  <button 
                    className="btn btn-secondary btn-sm"
                    onClick={() => handleEditAccount(account)}
                  >
                    <Edit size={14} />
                  </button>
                  <button 
                    className="btn btn-danger btn-sm"
                    onClick={() => handleDeleteAccount(account.id, account.name)}
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              </div>
              
              {account.description && (
                <p className="account-description">{account.description}</p>
              )}
              
              <div className="account-created">
                Created: {new Date(account.created_at).toLocaleDateString()}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Add/Edit Account Modal */}
      {showModal && (
        <div className="modal-overlay">
          <div className="modal-content">
            <div className="modal-header">
              <h2 className="modal-title">
                {editingAccount ? 'Edit Account' : 'Add New Account'}
              </h2>
              <button
                onClick={() => setShowModal(false)}
                className="modal-close"
              >
                <X size={24} />
              </button>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label className="form-label">Account Name</label>
                <input
                  type="text"
                  name="name"
                  value={formData.name}
                  onChange={handleInputChange}
                  placeholder="e.g., Main Node, Backup Node"
                  required
                  className="form-input"
                />
              </div>

              <div className="form-group">
                <label className="form-label">POKT Address</label>
                <input
                  type="text"
                  name="address"
                  value={formData.address}
                  onChange={handleInputChange}
                  placeholder="pokt1..."
                  required
                  className="form-input monospace"
                />
                <p className="form-help">
                  Enter your Pocket Network address (starts with "pokt1")
                </p>
              </div>

              <div className="form-group">
                <label className="form-label">Description (Optional)</label>
                <input
                  type="text"
                  name="description"
                  value={formData.description}
                  onChange={handleInputChange}
                  placeholder="e.g., Main validator node, Backup node"
                  className="form-input"
                />
                <p className="form-help">
                  Add a description to help identify this account
                </p>
              </div>

              <div className="modal-actions">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="btn btn-secondary"
                  disabled={submitting}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={submitting}
                >
                  {submitting ? (
                    <>
                      <div className="loading-spinner"></div>
                      {editingAccount ? 'Updating...' : 'Adding...'}
                    </>
                  ) : (
                    editingAccount ? 'Update Account' : 'Add Account'
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default Accounts;