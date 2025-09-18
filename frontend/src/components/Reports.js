import React, { useState } from 'react';
import { reportsAPI, downloadFile } from '../services/api';
import { Download, FileText, Calendar } from 'lucide-react';
import toast from 'react-hot-toast';

function Reports() {
  const [loading, setLoading] = useState(false);
  const [timeFilter, setTimeFilter] = useState('monthly');

  const handleDownloadReport = async () => {
    try {
      setLoading(true);
      toast.loading('Generating report...');
      
      const blob = await reportsAPI.generate({ time_filter: timeFilter });
      const filename = `WeaversNodes_Report_${timeFilter}_${new Date().toISOString().split('T')[0]}.pdf`;
      
      downloadFile(blob, filename);
      toast.dismiss();
      toast.success('Report downloaded successfully!');
    } catch (error) {
      console.error('Error generating report:', error);
      toast.dismiss();
      toast.error('Failed to generate report');
    } finally {
      setLoading(false);
    }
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
          Reports & Analytics
        </h1>
        <p style={{ color: 'rgba(255, 255, 255, 0.7)' }}>
          Generate and download professional reports with WeaversNodes branding
        </p>
      </div>

      <div className="card" style={{ maxWidth: '600px' }}>
        <div style={{ marginBottom: '24px' }}>
          <h3 style={{ color: '#ffffff', marginBottom: '16px' }}>
            <FileText size={20} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
            Generate Report
          </h3>
          
          <div style={{ marginBottom: '24px' }}>
            <label style={{ 
              display: 'block', 
              marginBottom: '8px', 
              color: 'rgba(255, 255, 255, 0.9)',
              fontWeight: '600'
            }}>
              Report Period
            </label>
            <select 
              value={timeFilter}
              onChange={(e) => setTimeFilter(e.target.value)}
              style={{
                width: '100%',
                padding: '12px 16px',
                background: 'rgba(255, 255, 255, 0.05)',
                border: '1px solid rgba(255, 255, 255, 0.1)',
                borderRadius: '8px',
                color: '#ffffff',
                fontSize: '14px'
              }}
            >
              <option value="daily">Daily Report</option>
              <option value="weekly">Weekly Report</option>
              <option value="monthly">Monthly Report</option>
              <option value="all">All Time Report</option>
            </select>
          </div>

          <button
            onClick={handleDownloadReport}
            disabled={loading}
            className="btn btn-primary"
            style={{ width: '100%' }}
          >
            {loading ? (
              <>
                <div className="spinner"></div>
                Generating...
              </>
            ) : (
              <>
                <Download size={16} />
                Download PDF Report
              </>
            )}
          </button>
        </div>

        <div style={{ 
          padding: '20px', 
          background: 'rgba(87, 195, 255, 0.1)', 
          borderRadius: '12px',
          border: '1px solid rgba(87, 195, 255, 0.2)'
        }}>
          <h4 style={{ color: '#57C3FF', marginBottom: '12px' }}>Report Features</h4>
          <ul style={{ 
            color: 'rgba(255, 255, 255, 0.8)', 
            fontSize: '14px',
            listStyle: 'none',
            padding: 0
          }}>
            <li style={{ marginBottom: '8px' }}>✓ Professional WeaversNodes branding</li>
            <li style={{ marginBottom: '8px' }}>✓ Complete portfolio summary</li>
            <li style={{ marginBottom: '8px' }}>✓ Historical performance data</li>
            <li style={{ marginBottom: '8px' }}>✓ Account-by-account breakdown</li>
            <li style={{ marginBottom: '8px' }}>✓ Current market prices and USD values</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

export default Reports;