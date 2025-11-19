import axios from 'axios';
import { Transaction, TransactionStats, FraudAlert, FraudTrend, MerchantFraud, CategoryFraud } from '../types';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Transaction Services
export const transactionService = {
  async uploadCSV(file: File): Promise<Transaction[]> {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/transactions/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  async getTransactions(skip = 0, limit = 100, fraudOnly = false): Promise<Transaction[]> {
    const response = await api.get('/transactions', {
      params: { skip, limit, fraud_only: fraudOnly },
    });
    return response.data;
  },

  async getTransactionStats(): Promise<TransactionStats> {
    const response = await api.get('/transactions/stats/summary');
    return response.data;
  },

  async deleteTransaction(id: string): Promise<void> {
    await api.delete(`/transactions/${id}`);
  },
};

// Fraud Detection Services
export const fraudService = {
  async trainFromCSV(file: File): Promise<any> {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/fraud/train-from-csv', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  async predictFromCSV(file: File): Promise<any> {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/fraud/predict-csv', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  async analyzeTransaction(transactionId: string): Promise<any> {
    const response = await api.post(`/fraud/analyze-transaction/${transactionId}`);
    return response.data;
  },

  async getFraudAlerts(status = 'pending', limit = 100): Promise<FraudAlert[]> {
    const response = await api.get('/fraud/alerts', {
      params: { status, limit },
    });
    return response.data;
  },

  async resolveFraudAlert(alertId: string, action: string, notes = ''): Promise<any> {
    const response = await api.put(`/fraud/alerts/${alertId}/resolve`, {
      action,
      notes,
    });
    return response.data;
  },
};

// Dashboard Services
export const dashboardService = {
  async getFraudTrends(): Promise<FraudTrend[]> {
    const response = await api.get('/dashboard/fraud-trends');
    return response.data;
  },

  async getTopFraudMerchants(): Promise<MerchantFraud[]> {
    const response = await api.get('/dashboard/top-fraud-merchants');
    return response.data;
  },

  async getFraudByCategory(): Promise<CategoryFraud[]> {
    const response = await api.get('/dashboard/fraud-by-category');
    return response.data;
  },
};

// Reports Services
export const reportService = {
  async generatePDFReport(): Promise<Blob> {
    const response = await api.get('/reports/fraud-summary/pdf', {
      responseType: 'blob',
    });
    return response.data;
  },

  async generateExcelReport(): Promise<Blob> {
    const response = await api.get('/reports/fraud-summary/excel', {
      responseType: 'blob',
    });
    return response.data;
  },
};

export { api };