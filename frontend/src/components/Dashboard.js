import React, { useState, useEffect } from 'react';
import { dashboardAPI } from '../services/api';
import './Dashboard.css';
import { formatCurrency, formatUSD, formatPercentage } from '../services/api';
import { 
  TrendingUp, 
  Users, 
  Calendar, 
  DollarSign,
  RefreshCw,
  Hash,
  Wallet,
  Lock
} from 'lucide-react';
import toast from 'react-hot-toast';

function Dashboard() {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [lastUpdated, setLastUpdated] = useState(null);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      console.log('Fetching dashboard data...');
      const data = await dashboardAPI.getSummary();
      console.log('Dashboard data received:', {
        current_height: data.current_height,
        pokt_price: data.pokt_price,
        pokt_change_24h: data.pokt_change_24h
      });
      setDashboardData(data);
      setLastUpdated(new Date());
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const handleSync = async () => {
    try {
      setSyncing(true);
      console.log('Starting sync process...');
      
      // Sync both accounts and system metrics (including current height)
      const [accountSyncResult, priceSyncResult] = await Promise.all([
        dashboardAPI.syncAccounts(),
        dashboardAPI.syncPrice()
      ]);
      
      console.log('Sync completed:', { accountSyncResult, priceSyncResult });
      toast.success('Full sync completed - accounts and system data updated');
      
      // Refresh data multiple times to ensure we get updated data
      // First refresh after 3 seconds (give sync time to complete)
      setTimeout(() => {
        console.log('First refresh (3s)...');
        fetchDashboardData();
        toast.info('Refreshing data...');
      }, 3000);
      
      // Second refresh after 6 seconds
      setTimeout(() => {
        console.log('Second refresh (6s)...');
        fetchDashboardData();
        toast.success('Data refreshed');
      }, 6000);
      
      // Third refresh after 10 seconds (in case sync takes longer)
      setTimeout(() => {
        console.log('Third refresh (10s)...');
        fetchDashboardData();
      }, 10000);
      
    } catch (error) {
      console.error('Error syncing data:', error);
      toast.error('Failed to sync data');
    } finally {
      // Keep syncing state for a bit longer to show progress
      setTimeout(() => {
        setSyncing(false);
      }, 5000);
    }
  };

  if (loading) {
    return (
      <div className="dashboard-loading">
        <div className="spinner-lg"></div>
        <p>Loading your portfolio...</p>
      </div>
    );
  }

  const stats = [
    {
      title: 'POKT Price',
      value: dashboardData?.pokt_price ? `$${dashboardData.pokt_price.toFixed(6)}` : 'N/A',
      icon: DollarSign,
      color: '#57C3FF',
      change: dashboardData?.pokt_change_24h ? formatPercentage(dashboardData.pokt_change_24h) : 'N/A'
    },
    {
      title: 'Total Balance',
      value: formatCurrency(dashboardData?.total_balance),
      icon: Wallet,
      color: '#28a745',
      change: dashboardData?.total_balance_usd ? formatUSD(dashboardData.total_balance_usd) : 'N/A'
    },
    {
      title: 'Total Staked',
      value: formatCurrency(dashboardData?.total_staked),
      icon: Lock,
      color: '#7851EC',
      change: dashboardData?.total_staked_usd ? formatUSD(dashboardData.total_staked_usd) : 'N/A'
    },
    {
      title: 'Current Height',
      value: dashboardData?.current_height?.toLocaleString() || 'N/A',
      icon: Hash,
      color: '#192633',
      change: 'Latest blockchain block'
    },
    {
      title: 'Total Accounts',
      value: dashboardData?.total_accounts || 0,
      icon: Users,
      color: '#7851EC',
      change: 'Active POKT accounts'
    },
    {
      title: 'Daily Rewards',
      value: formatCurrency(dashboardData?.total_daily_rewards),
      icon: TrendingUp,
      color: '#28a745',
      change: 'Today\'s earnings'
    },
    {
      title: 'Weekly Rewards',
      value: formatCurrency(dashboardData?.total_weekly_rewards),
      icon: Calendar,
      color: '#ffc107',
      change: 'Last 7 days'
    },
    {
      title: 'Monthly Rewards',
      value: formatCurrency(dashboardData?.total_monthly_rewards),
      icon: TrendingUp,
      color: '#dc3545',
      change: 'Last 30 days'
    }
  ];

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <div className="dashboard-title">
          <h1>Portfolio Overview</h1>
          <p>Monitor your Pocket Network investments and rewards</p>
          {lastUpdated && (
            <p className="last-updated">
              Last updated: {lastUpdated.toLocaleTimeString()}
            </p>
          )}
        </div>
        <div className="dashboard-actions">
          <button 
            onClick={fetchDashboardData}
            className="btn btn-outline"
            title="Refresh dashboard data"
          >
            <RefreshCw size={16} />
            Refresh
          </button>
          <button 
            onClick={handleSync}
            className="btn btn-secondary"
            disabled={syncing}
            title="Sync account data from blockchain"
          >
            <RefreshCw className={syncing ? 'spinning' : ''} size={16} />
            {syncing ? 'Syncing...' : 'Sync Data'}
          </button>
        </div>
      </div>

      <div className="stats-grid">
        {stats.map((stat, index) => (
          <div key={index} className="stat-card">
            <div className="stat-header">
              <div className="stat-icon" style={{ color: stat.color }}>
                <stat.icon size={24} />
              </div>
              <div className="stat-info">
                <div className="stat-title">{stat.title}</div>
                <div className="stat-value">{stat.value}</div>
                <div className="stat-change">{stat.change}</div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {dashboardData?.accounts && dashboardData.accounts.length > 0 && (
        <div className="accounts-overview">
          <h2>Account Performance</h2>
          <div className="accounts-table">
            <div className="table-header">
              <div>Account</div>
              <div>Balance</div>
              <div>Staked</div>
              <div>Daily</div>
              <div>Weekly</div>
              <div>Monthly</div>
            </div>
            {dashboardData.accounts.map((account) => (
              <div key={account.id} className="table-row">
                <div className="account-info">
                  <div className="account-name">{account.name}</div>
                  <div className="account-address">
                    {account.address.slice(0, 12)}...{account.address.slice(-8)}
                  </div>
                </div>
                <div className="balance-value">
                  {formatCurrency(account.balance)}
                  {account.balance_usd && (
                    <div className="usd-value">{formatUSD(account.balance_usd)}</div>
                  )}
                </div>
                <div className="staked-value">
                  {formatCurrency(account.staked_balance)}
                  {account.staked_balance_usd && (
                    <div className="usd-value">{formatUSD(account.staked_balance_usd)}</div>
                  )}
                </div>
                <div className="reward-value">{formatCurrency(account.daily_rewards)}</div>
                <div className="reward-value">{formatCurrency(account.weekly_rewards)}</div>
                <div className="reward-value">{formatCurrency(account.monthly_rewards)}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default Dashboard;