import React, { useState } from 'react';
import { fraudService } from '../services/api';

const FraudPrediction: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [predicting, setPredicting] = useState(false);
  const [predictions, setPredictions] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = event.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
      setError(null);
      setPredictions(null);
    }
  };

  const handlePrediction = async () => {
    if (!file) {
      setError('Please select a CSV file for prediction');
      return;
    }

    try {
      setPredicting(true);
      setError(null);
      
      const startTime = Date.now();
      const result = await fraudService.predictFromCSV(file);
      const predictionTime = (Date.now() - startTime) / 1000;

      setPredictions({
        ...result,
        predictionTime,
        fileName: file.name
      });
    } catch (error: any) {
      setError(error.response?.data?.detail || 'Prediction failed');
    } finally {
      setPredicting(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Fraud Prediction</h1>
        <p className="text-gray-600 mt-2">
          Use the trained ML models to predict fraud on new transaction data.
        </p>
      </div>

      {/* Upload Section */}
      <div className="bg-white p-6 rounded-lg shadow-sm border mb-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">🔮 Upload Data for Prediction</h2>
        
        <div className="flex items-center space-x-4">
          <input
            type="file"
            accept=".csv"
            onChange={handleFileChange}
            className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-primary-50 file:text-primary-700 hover:file:bg-primary-100"
          />
          <button
            onClick={handlePrediction}
            disabled={!file || predicting}
            className={`px-6 py-2 rounded-lg font-medium whitespace-nowrap ${
              !file || predicting
                ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                : 'bg-primary-600 text-white hover:bg-primary-700'
            }`}
          >
            {predicting ? (
              <span className="flex items-center">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Predicting...
              </span>
            ) : (
              'Predict Fraud'
            )}
          </button>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-center">
            <span className="text-red-600 text-xl mr-3">❌</span>
            <div>
              <h3 className="text-red-800 font-medium">Prediction Error</h3>
              <p className="text-red-600 text-sm mt-1">{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* Prediction Results */}
      {predictions && (
        <div className="space-y-6">
          {/* Summary */}
          <div className="bg-green-50 border border-green-200 rounded-lg p-6">
            <div className="flex items-center mb-4">
              <span className="text-green-600 text-xl mr-3">✅</span>
              <div>
                <h3 className="text-green-800 font-medium">Prediction Completed</h3>
                <p className="text-green-600 text-sm mt-1">
                  Processed in {predictions.predictionTime?.toFixed(2)} seconds
                </p>
              </div>
            </div>

            {predictions.summary && (
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div className="bg-white p-4 rounded border">
                  <p className="text-sm text-gray-600">Total Transactions</p>
                  <p className="text-2xl font-bold text-blue-600">
                    {predictions.summary.total_transactions}
                  </p>
                </div>
                <div className="bg-white p-4 rounded border">
                  <p className="text-sm text-gray-600">Predicted Frauds</p>
                  <p className="text-2xl font-bold text-red-600">
                    {predictions.summary.fraud_transactions}
                  </p>
                </div>
                <div className="bg-white p-4 rounded border">
                  <p className="text-sm text-gray-600">Fraud Rate</p>
                  <p className="text-2xl font-bold text-yellow-600">
                    {predictions.summary.fraud_rate_percentage?.toFixed(1)}%
                  </p>
                </div>
                <div className="bg-white p-4 rounded border">
                  <p className="text-sm text-gray-600">Avg Fraud Score</p>
                  <p className="text-2xl font-bold text-purple-600">
                    {predictions.summary.average_fraud_score?.toFixed(3)}
                  </p>
                </div>
              </div>
            )}
          </div>

          {/* Detailed Results */}
          <div className="bg-white rounded-lg shadow-sm border">
            <div className="p-6 border-b">
              <h3 className="text-lg font-semibold text-gray-900">Detailed Predictions</h3>
            </div>
            
            {predictions.predictions && predictions.predictions.length > 0 && (
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Row #
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Amount
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Merchant
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Fraud Prediction
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Fraud Score
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Risk Level
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {predictions.predictions.slice(0, 50).map((prediction: any, index: number) => (
                      <tr key={index} className={`hover:bg-gray-50 ${
                        prediction.fraud_prediction?.is_fraud ? 'bg-red-50' : ''
                      }`}>
                        <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                          {prediction.row_number}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          ${prediction.transaction_data?.amount?.toFixed(2)}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {prediction.transaction_data?.merchant_id}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                            prediction.fraud_prediction?.is_fraud 
                              ? 'bg-red-100 text-red-800' 
                              : 'bg-green-100 text-green-800'
                          }`}>
                            {prediction.fraud_prediction?.is_fraud ? 'FRAUD' : 'NORMAL'}
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {(prediction.fraud_prediction?.fraud_score * 100)?.toFixed(1)}%
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                            prediction.fraud_prediction?.risk_level === 'high' ? 'bg-red-100 text-red-800' :
                            prediction.fraud_prediction?.risk_level === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                            'bg-green-100 text-green-800'
                          }`}>
                            {prediction.fraud_prediction?.risk_level?.toUpperCase()}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            
            {predictions.predictions && predictions.predictions.length > 50 && (
              <div className="p-4 text-center text-gray-500 text-sm border-t">
                Showing first 50 results out of {predictions.predictions.length} total predictions
              </div>
            )}
          </div>
        </div>
      )}

      {/* Instructions */}
      <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-6">
        <h3 className="text-blue-800 font-medium mb-3">📋 Prediction Instructions</h3>
        <div className="text-blue-700 text-sm space-y-2">
          <p>1. <strong>Model Required:</strong> Ensure ML models are trained before making predictions</p>
          <p>2. <strong>Data Format:</strong> Upload CSV file with same format as training data</p>
          <p>3. <strong>Results:</strong> Each transaction gets fraud probability, risk level, and reasoning</p>
          <p>4. <strong>Thresholds:</strong> High risk (&gt;70%), Medium risk (30-70%), Low risk (&lt;30%)</p>
        </div>
      </div>
    </div>
  );
};

export default FraudPrediction;