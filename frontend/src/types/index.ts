export interface Transaction {
  id: string;
  amount: number;
  merchant_id: string;
  merchant_category: string;
  location: string;
  user_id: string;
  account_id: string;
  transaction_type: string;
  timestamp: string;
  device_id?: string;
  ip_address?: string;
  is_fraud: boolean;
  fraud_score: number;
  fraud_reasons: string[];
  processed_at?: string;
}

export interface FraudAlert {
  id: string;
  transaction_id: string;
  user_id: string;
  alert_type: string;
  severity: string;
  fraud_score: number;
  fraud_reasons: string[];
  status: string;
  created_at: string;
  resolved_at?: string;
  resolved_by?: string;
  notes?: string;
}

export interface TransactionStats {
  total_transactions: number;
  total_amount: number;
  fraud_transactions: number;
  fraud_amount: number;
  fraud_rate: number;
  avg_fraud_score: number;
}

export interface FraudTrend {
  date: string;
  fraud_count: number;
  total_count: number;
  fraud_rate: number;
}

export interface MerchantFraud {
  merchant_id: string;
  total_transactions: number;
  fraud_transactions: number;
  fraud_rate: number;
  total_amount: number;
  fraud_amount: number;
}

export interface CategoryFraud {
  category: string;
  total_transactions: number;
  fraud_transactions: number;
  fraud_rate: number;
  total_amount: number;
  fraud_amount: number;
}

export interface PredictionResult {
  is_fraud: boolean;
  fraud_score: number;
  confidence: number;
  fraud_reasons: string[];
  risk_level: string;
  prediction_timestamp: string;
}