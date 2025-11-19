import React, { useState } from 'react';
import { reportService } from '../services/api';

const Reports: React.FC = () => {
  const [generating, setGenerating] = useState<string | null>(null);

  const handleGenerateReport = async (type: 'pdf' | 'excel') => {
    try {
      setGenerating(type);
      
      let blob: Blob;
      let filename: string;
      
      if (type === 'pdf') {
        blob = await reportService.generatePDFReport();
        filename = `fraud_report_${new Date().toISOString().split('T')[0]}.pdf`;
      } else {
        blob = await reportService.generateExcelReport();
        filename = `fraud_report_${new Date().toISOString().split('T')[0]}.xlsx`;
      }
      
      // Download file
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
      
    } catch (error) {
      console.error(`Error generating ${type} report:`, error);
    } finally {
      setGenerating(null);
    }
  };

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Reports</h1>
        <p className="text-gray-600 mt-2">Generate comprehensive fraud detection reports</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* PDF Report */}
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center mb-4">
            <div className="p-2 bg-red-100 rounded-lg mr-4">
              <span className="text-2xl">📄</span>
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900">PDF Report</h3>
              <p className="text-sm text-gray-600">Comprehensive fraud analysis report</p>
            </div>
          </div>
          
          <div className="space-y-2 text-sm text-gray-600 mb-4">
            <p>• Transaction statistics and trends</p>
            <p>• Fraud detection model performance</p>
            <p>• Risk analysis by merchant and category</p>
            <p>• Visual charts and graphs</p>
          </div>
          
          <button
            onClick={() => handleGenerateReport('pdf')}
            disabled={generating === 'pdf'}
            className={`w-full py-2 px-4 rounded-lg font-medium ${
              generating === 'pdf'
                ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                : 'bg-red-600 text-white hover:bg-red-700'
            }`}
          >
            {generating === 'pdf' ? 'Generating PDF...' : 'Generate PDF Report'}
          </button>
        </div>

        {/* Excel Report */}
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center mb-4">
            <div className="p-2 bg-green-100 rounded-lg mr-4">
              <span className="text-2xl">📊</span>
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Excel Report</h3>
              <p className="text-sm text-gray-600">Detailed data export for analysis</p>
            </div>
          </div>
          
          <div className="space-y-2 text-sm text-gray-600 mb-4">
            <p>• Complete transaction dataset</p>
            <p>• Fraud scores and classifications</p>
            <p>• Merchant and category breakdowns</p>
            <p>• Ready for pivot tables and analysis</p>
          </div>
          
          <button
            onClick={() => handleGenerateReport('excel')}
            disabled={generating === 'excel'}
            className={`w-full py-2 px-4 rounded-lg font-medium ${
              generating === 'excel'
                ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                : 'bg-green-600 text-white hover:bg-green-700'
            }`}
          >
            {generating === 'excel' ? 'Generating Excel...' : 'Generate Excel Report'}
          </button>
        </div>
      </div>

      {/* Report Information */}
      <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-6">
        <h3 className="text-blue-800 font-medium mb-3">📋 Report Information</h3>
        <div className="text-blue-700 text-sm space-y-2">
          <p><strong>Data Source:</strong> Reports are generated from current database transactions</p>
          <p><strong>Update Frequency:</strong> Reports reflect real-time data at generation time</p>
          <p><strong>File Formats:</strong> PDF for presentation, Excel for detailed analysis</p>
          <p><strong>Download:</strong> Files will automatically download when ready</p>
        </div>
      </div>
    </div>
  );
};

export default Reports;