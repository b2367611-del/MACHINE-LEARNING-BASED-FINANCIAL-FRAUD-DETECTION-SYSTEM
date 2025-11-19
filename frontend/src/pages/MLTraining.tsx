import React, { useState } from 'react';
import { fraudService } from '../services/api';

const MLTraining: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [training, setTraining] = useState(false);
  const [trainingResult, setTrainingResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = event.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
      setError(null);
      setTrainingResult(null);
    }
  };

  const handleTraining = async () => {
    if (!file) {
      setError('Please select a CSV file for training');
      return;
    }

    try {
      setTraining(true);
      setError(null);
      
      const startTime = Date.now();
      const result = await fraudService.trainFromCSV(file);
      const trainingTime = (Date.now() - startTime) / 1000;

      setTrainingResult({
        ...result,
        trainingTime,
        fileName: file.name
      });
    } catch (error: any) {
      setError(error.response?.data?.detail || 'Training failed');
    } finally {
      setTraining(false);
    }
  };

  const handleDrop = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    const droppedFile = event.dataTransfer.files[0];
    if (droppedFile && (droppedFile.type === 'text/csv' || droppedFile.name.endsWith('.csv'))) {
      setFile(droppedFile);
      setError(null);
      setTrainingResult(null);
    } else {
      setError('Please drop a valid CSV file');
    }
  };

  const handleDragOver = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Machine Learning Model Training</h1>
        <p className="text-gray-600 mt-2">
          Train the fraud detection models using your CSV data. The system uses ensemble learning with Isolation Forest, Random Forest, and XGBoost.
        </p>
      </div>

      {/* Training Area */}
      <div className="bg-white p-6 rounded-lg shadow-sm border">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">🤖 Upload Training Data</h2>
        
        <div
          className={`border-2 border-dashed rounded-lg p-8 text-center ${
            file ? 'border-green-300 bg-green-50' : 'border-gray-300 hover:border-primary-400'
          }`}
          onDrop={handleDrop}
          onDragOver={handleDragOver}
        >
          {file ? (
            <div>
              <div className="text-4xl mb-4">📊</div>
              <p className="text-lg font-medium text-green-700">{file.name}</p>
              <p className="text-sm text-green-600">Size: {(file.size / 1024 / 1024).toFixed(2)} MB</p>
              <p className="text-xs text-green-500 mt-2">Ready for ML training</p>
            </div>
          ) : (
            <div>
              <div className="text-4xl mb-4">🎯</div>
              <p className="text-lg font-medium text-gray-700">Drop training CSV file here</p>
              <p className="text-sm text-gray-500 mt-2">CSV file with transaction data and fraud labels</p>
            </div>
          )}
        </div>

        <div className="mt-4 flex justify-center">
          <input
            type="file"
            accept=".csv"
            onChange={handleFileChange}
            className="hidden"
            id="training-file-input"
          />
          <label
            htmlFor="training-file-input"
            className="bg-primary-600 text-white px-6 py-2 rounded-lg hover:bg-primary-700 cursor-pointer mr-4"
          >
            Select Training File
          </label>
          <button
            onClick={handleTraining}
            disabled={!file || training}
            className={`px-6 py-2 rounded-lg font-medium ${
              !file || training
                ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                : 'bg-success-600 text-white hover:bg-success-700'
            }`}
          >
            {training ? (
              <span className="flex items-center">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Training Models...
              </span>
            ) : (
              'Train ML Models'
            )}
          </button>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="mt-6 bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-center">
            <span className="text-red-600 text-xl mr-3">❌</span>
            <div>
              <h3 className="text-red-800 font-medium">Training Error</h3>
              <p className="text-red-600 text-sm mt-1">{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* Training Results */}
      {trainingResult && (
        <div className="mt-6 bg-green-50 border border-green-200 rounded-lg p-6">
          <div className="flex items-center mb-4">
            <span className="text-green-600 text-xl mr-3">✅</span>
            <div>
              <h3 className="text-green-800 font-medium">Training Completed Successfully</h3>
              <p className="text-green-600 text-sm mt-1">
                Models trained in {trainingResult.trainingTime?.toFixed(2)} seconds
              </p>
            </div>
          </div>

          {/* Training Statistics */}
          {trainingResult.training_stats && (
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
              <div className="bg-white p-4 rounded border">
                <p className="text-sm text-gray-600">Total Transactions</p>
                <p className="text-2xl font-bold text-blue-600">
                  {trainingResult.training_stats.total_transactions?.toLocaleString()}
                </p>
              </div>
              <div className="bg-white p-4 rounded border">
                <p className="text-sm text-gray-600">Fraud Transactions</p>
                <p className="text-2xl font-bold text-red-600">
                  {trainingResult.training_stats.fraud_transactions?.toLocaleString()}
                </p>
              </div>
              <div className="bg-white p-4 rounded border">
                <p className="text-sm text-gray-600">Normal Transactions</p>
                <p className="text-2xl font-bold text-green-600">
                  {trainingResult.training_stats.normal_transactions?.toLocaleString()}
                </p>
              </div>
              <div className="bg-white p-4 rounded border">
                <p className="text-sm text-gray-600">Fraud Rate</p>
                <p className="text-2xl font-bold text-yellow-600">
                  {trainingResult.training_stats.fraud_percentage?.toFixed(1)}%
                </p>
              </div>
            </div>
          )}

          {/* Model Information */}
          <div className="bg-white p-4 rounded border">
            <h4 className="font-medium text-gray-900 mb-3">🔬 Model Information</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-gray-600">Training File</p>
                <p className="font-medium">{trainingResult.fileName}</p>
              </div>
              <div>
                <p className="text-gray-600">Model Status</p>
                <p className="font-medium text-green-600">
                  {trainingResult.model_info?.model_trained ? 'Trained & Ready' : 'Not Trained'}
                </p>
              </div>
              <div>
                <p className="text-gray-600">Training Source</p>
                <p className="font-medium">{trainingResult.model_info?.training_source || 'CSV Upload'}</p>
              </div>
              <div>
                <p className="text-gray-600">Training Time</p>
                <p className="font-medium">{trainingResult.trainingTime?.toFixed(2)}s</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Model Information */}
      <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-6">
        <h3 className="text-blue-800 font-medium mb-3">🧠 Model Architecture</h3>
        <div className="text-blue-700 text-sm space-y-2">
          <p><strong>Ensemble Learning:</strong> Combines three powerful algorithms for optimal fraud detection</p>
          <div className="ml-4 space-y-1">
            <p>• <strong>Isolation Forest:</strong> Anomaly detection for unusual patterns</p>
            <p>• <strong>Random Forest:</strong> Decision trees for classification accuracy</p>
            <p>• <strong>XGBoost:</strong> Gradient boosting for high-performance predictions</p>
          </div>
          <p><strong>Training Split:</strong> 70% training data, 30% validation data</p>
          <p><strong>Features:</strong> Automatically extracts and processes transaction features including amount, merchant, location, and temporal patterns</p>
        </div>
      </div>

      {/* Training Instructions */}
      <div className="mt-6 bg-yellow-50 border border-yellow-200 rounded-lg p-6">
        <h3 className="text-yellow-800 font-medium mb-3">📋 Training Instructions</h3>
        <div className="text-yellow-700 text-sm space-y-2">
          <p>1. <strong>Data Requirements:</strong> CSV file with transaction data and fraud labels (is_fraud column)</p>
          <p>2. <strong>Recommended Size:</strong> At least 1,000 transactions for effective training</p>
          <p>3. <strong>Balanced Dataset:</strong> Include both fraud and normal transactions for best results</p>
          <p>4. <strong>Training Time:</strong> Larger datasets may take longer to process</p>
          <p>5. <strong>Model Updates:</strong> Re-training will replace the existing model</p>
        </div>
      </div>
    </div>
  );
};

export default MLTraining;