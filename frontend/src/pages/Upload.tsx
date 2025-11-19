import React, { useState } from 'react';
import { transactionService } from '../services/api';

const Upload: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = event.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
      setError(null);
      setUploadResult(null);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file first');
      return;
    }

    try {
      setUploading(true);
      setError(null);
      
      const startTime = Date.now();
      const transactions = await transactionService.uploadCSV(file);
      const uploadTime = (Date.now() - startTime) / 1000;

      setUploadResult({
        count: transactions.length,
        uploadTime,
        fileName: file.name,
        transactions: transactions.slice(0, 5) // Show first 5 for preview
      });
    } catch (error: any) {
      setError(error.response?.data?.detail || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  const handleDrop = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    const droppedFile = event.dataTransfer.files[0];
    if (droppedFile && (droppedFile.type === 'text/csv' || droppedFile.name.endsWith('.csv'))) {
      setFile(droppedFile);
      setError(null);
      setUploadResult(null);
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
        <h1 className="text-2xl font-bold text-gray-900">Upload Transaction Data</h1>
        <p className="text-gray-600 mt-2">
          Upload CSV files containing transaction data. The system will automatically clear existing data and load the new transactions.
        </p>
      </div>

      {/* Upload Area */}
      <div className="bg-white p-6 rounded-lg shadow-sm border">
        <div
          className={`border-2 border-dashed rounded-lg p-8 text-center ${
            file ? 'border-green-300 bg-green-50' : 'border-gray-300 hover:border-primary-400'
          }`}
          onDrop={handleDrop}
          onDragOver={handleDragOver}
        >
          {file ? (
            <div>
              <div className="text-4xl mb-4">📄</div>
              <p className="text-lg font-medium text-green-700">{file.name}</p>
              <p className="text-sm text-green-600">Size: {(file.size / 1024 / 1024).toFixed(2)} MB</p>
            </div>
          ) : (
            <div>
              <div className="text-4xl mb-4">📤</div>
              <p className="text-lg font-medium text-gray-700">Drop CSV file here or click to select</p>
              <p className="text-sm text-gray-500 mt-2">Supports CSV files up to 100MB</p>
            </div>
          )}
        </div>

        <div className="mt-4 flex justify-center">
          <input
            type="file"
            accept=".csv"
            onChange={handleFileChange}
            className="hidden"
            id="file-input"
          />
          <label
            htmlFor="file-input"
            className="bg-primary-600 text-white px-6 py-2 rounded-lg hover:bg-primary-700 cursor-pointer mr-4"
          >
            Select CSV File
          </label>
          <button
            onClick={handleUpload}
            disabled={!file || uploading}
            className={`px-6 py-2 rounded-lg font-medium ${
              !file || uploading
                ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                : 'bg-success-600 text-white hover:bg-success-700'
            }`}
          >
            {uploading ? 'Uploading...' : 'Upload & Process'}
          </button>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="mt-6 bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-center">
            <span className="text-red-600 text-xl mr-3">❌</span>
            <div>
              <h3 className="text-red-800 font-medium">Upload Error</h3>
              <p className="text-red-600 text-sm mt-1">{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* Success Display */}
      {uploadResult && (
        <div className="mt-6 bg-green-50 border border-green-200 rounded-lg p-6">
          <div className="flex items-center mb-4">
            <span className="text-green-600 text-xl mr-3">✅</span>
            <div>
              <h3 className="text-green-800 font-medium">Upload Successful</h3>
              <p className="text-green-600 text-sm mt-1">
                Processed {uploadResult.count} transactions in {uploadResult.uploadTime.toFixed(2)} seconds
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
            <div className="bg-white p-4 rounded border">
              <p className="text-sm text-gray-600">File Name</p>
              <p className="font-medium">{uploadResult.fileName}</p>
            </div>
            <div className="bg-white p-4 rounded border">
              <p className="text-sm text-gray-600">Transactions</p>
              <p className="font-medium">{uploadResult.count.toLocaleString()}</p>
            </div>
            <div className="bg-white p-4 rounded border">
              <p className="text-sm text-gray-600">Processing Time</p>
              <p className="font-medium">{uploadResult.uploadTime.toFixed(2)}s</p>
            </div>
          </div>

          {uploadResult.transactions && uploadResult.transactions.length > 0 && (
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Sample Transactions (First 5)</h4>
              <div className="overflow-x-auto">
                <table className="min-w-full bg-white border rounded">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Amount</th>
                      <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Merchant</th>
                      <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Category</th>
                      <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Location</th>
                      <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Fraud</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-200">
                    {uploadResult.transactions.map((tx: any, index: number) => (
                      <tr key={index} className="hover:bg-gray-50">
                        <td className="px-4 py-2 text-sm">${tx.amount}</td>
                        <td className="px-4 py-2 text-sm">{tx.merchant_id}</td>
                        <td className="px-4 py-2 text-sm">{tx.merchant_category}</td>
                        <td className="px-4 py-2 text-sm">{tx.location}</td>
                        <td className="px-4 py-2 text-sm">
                          <span className={`px-2 py-1 text-xs rounded-full ${
                            tx.is_fraud ? 'bg-red-100 text-red-800' : 'bg-green-100 text-green-800'
                          }`}>
                            {tx.is_fraud ? 'Fraud' : 'Normal'}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Upload Instructions */}
      <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-6">
        <h3 className="text-blue-800 font-medium mb-3">📋 CSV Format Requirements</h3>
        <div className="text-blue-700 text-sm space-y-2">
          <p><strong>Required columns:</strong> trans_date_trans_time, cc_num, merchant, category, amt, first, last, gender, street, city, state, zip, lat, long, city_pop, job, dob, trans_num, unix_time, merch_lat, merch_long, is_fraud</p>
          <p><strong>Note:</strong> The system will automatically map column names and generate missing fields like user_id from first/last names.</p>
          <p><strong>Data Processing:</strong> Existing database records will be cleared before loading new data.</p>
        </div>
      </div>
    </div>
  );
};

export default Upload;