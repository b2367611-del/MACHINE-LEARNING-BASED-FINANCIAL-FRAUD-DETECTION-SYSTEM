import React, { useState, useEffect } from 'react';
import { fraudService } from '../services/api';

const FraudAlerts: React.FC = () => {
  const [alerts, setAlerts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAlerts();
  }, []);

  const loadAlerts = async () => {
    try {
      setLoading(true);
      const data = await fraudService.getFraudAlerts();
      setAlerts(data);
    } catch (error) {
      console.error('Error loading alerts:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Fraud Alerts</h1>
        <button
          onClick={loadAlerts}
          className="bg-primary-600 text-white px-4 py-2 rounded-lg hover:bg-primary-700"
        >
          Refresh
        </button>
      </div>

      {loading ? (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      ) : (
        <div className="bg-white shadow-sm border rounded-lg">
          {alerts.length > 0 ? (
            <div className="p-6">
              <p className="text-gray-600">Fraud alerts will appear here when detected.</p>
            </div>
          ) : (
            <div className="p-6 text-center">
              <div className="text-6xl mb-4">🎉</div>
              <h3 className="text-lg font-medium text-gray-900">No Active Fraud Alerts</h3>
              <p className="text-gray-600 mt-2">All transactions are currently within normal parameters.</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default FraudAlerts;