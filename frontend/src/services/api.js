import axios from 'axios';
import toast from 'react-hot-toast';

// API Configuration - Dynamic URL detection at runtime
const getApiBaseUrl = () => {
  // Always use the proxy path for production
  // This avoids CORS issues by routing through nginx
  console.log('Using nginx proxy API URL: /api');
  return '/api';
};

// Create axios instance with dynamic baseURL
export const api = axios.create({
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 seconds timeout
});

// Set baseURL dynamically for each request
api.interceptors.request.use(
  (config) => {
    // Set baseURL dynamically on each request
    config.baseURL = getApiBaseUrl();
    
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);


// Response interceptor to handle auth errors and common responses
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // Handle network errors
    if (!error.response) {
      toast.error('Network error. Please check your connection.');
      return Promise.reject(error);
    }

    const { status, data } = error.response;

    // Handle authentication errors
    if (status === 401) {
      localStorage.removeItem('token');
      delete api.defaults.headers.common['Authorization'];
      
      // Only redirect if not already on auth pages
      if (!window.location.pathname.includes('/login') && !window.location.pathname.includes('/register')) {
        toast.error('Session expired. Please log in again.');
        setTimeout(() => {
          window.location.href = '/login';
        }, 1000);
      }
    }

    // Handle validation errors
    if (status === 422 && data.detail) {
      if (Array.isArray(data.detail)) {
        data.detail.forEach(error => {
          toast.error(`${error.loc[error.loc.length - 1]}: ${error.msg}`);
        });
      } else {
        toast.error(data.detail);
      }
    }

    // Handle other client errors
    if (status >= 400 && status < 500 && data.detail) {
      if (typeof data.detail === 'string') {
        toast.error(data.detail);
      }
    }

    // Handle server errors
    if (status >= 500) {
      toast.error('Server error. Please try again later.');
    }

    return Promise.reject(error);
  }
);

// Authentication API
export const authAPI = {
  login: async (email, password) => {
    const response = await api.post('/auth/login', { email, password });
    return response.data;
  },

  register: async (userData) => {
    const response = await api.post('/auth/register', userData);
    return response.data;
  },

  getProfile: async () => {
    const response = await api.get('/auth/me');
    return response.data;
  },

  updateProfile: async (userData) => {
    const response = await api.put('/auth/profile', userData);
    return response.data;
  },

  changePassword: async (passwordData) => {
    const response = await api.post('/auth/change-password', passwordData);
    return response.data;
  },

  requestPasswordReset: async (email) => {
    const response = await api.post('/auth/reset-password-request', { email });
    return response.data;
  },

  confirmPasswordReset: async (token, newPassword) => {
    const response = await api.post('/auth/reset-password-confirm', {
      token,
      new_password: newPassword
    });
    return response.data;
  }
};

// Accounts API
export const accountsAPI = {
  getAll: async () => {
    const response = await api.get('/accounts');
    return response.data;
  },

  create: async (accountData) => {
    const response = await api.post('/accounts', accountData);
    return response.data;
  },

  update: async (accountId, accountData) => {
    const response = await api.put(`/accounts/${accountId}`, accountData);
    return response.data;
  },

  delete: async (accountId) => {
    const response = await api.delete(`/accounts/${accountId}`);
    return response.data;
  }
};

// Dashboard API
export const dashboardAPI = {
  getSummary: async () => {
    // Add timestamp to prevent caching
    const timestamp = Date.now();
    const response = await api.get(`/dashboard/summary?t=${timestamp}`);
    return response.data;
  },

  syncAccounts: async () => {
    const response = await api.post('/sync/accounts');
    return response.data;
  },

  syncPrice: async () => {
    const response = await api.post('/sync/price');
    return response.data;
  }
};

// Metrics API
export const metricsAPI = {
  getHistorical: async (accountId = null, days = 30) => {
    const params = { days };
    if (accountId) params.account_id = accountId;
    
    const response = await api.get('/metrics/historical', { params });
    return response.data;
  }
};

// Price API
export const priceAPI = {
  getCurrent: async () => {
    const response = await api.get('/price/current');
    return response.data;
  }
};

// Reports API
export const reportsAPI = {
  generate: async (reportRequest) => {
    const response = await api.post('/reports/generate', reportRequest, {
      responseType: 'blob'
    });
    return response.data;
  }
};

// Utility functions
export const downloadFile = (blob, filename) => {
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', filename);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
};

export const formatCurrency = (amount, currency = 'POKT', decimals = 2) => {
  if (amount === null || amount === undefined) return 'N/A';
  
  const formatted = Number(amount).toLocaleString('en-US', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals
  });
  
  return `${formatted} ${currency}`;
};

export const formatUSD = (amount, decimals = 2) => {
  if (amount === null || amount === undefined) return 'N/A';
  
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals
  }).format(amount);
};

export const formatPercentage = (value, decimals = 2) => {
  if (value === null || value === undefined) return 'N/A';
  
  const sign = value >= 0 ? '+' : '';
  return `${sign}${Number(value).toFixed(decimals)}%`;
};

export const truncateAddress = (address, start = 6, end = 4) => {
  if (!address) return '';
  if (address.length <= start + end) return address;
  
  return `${address.slice(0, start)}...${address.slice(-end)}`;
};

export default api;