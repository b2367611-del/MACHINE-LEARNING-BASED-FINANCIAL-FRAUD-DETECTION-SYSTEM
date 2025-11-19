import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Transactions from './pages/Transactions';
import FraudAlerts from './pages/FraudAlerts';
import Reports from './pages/Reports';
import Upload from './pages/Upload';
import MLTraining from './pages/MLTraining';
import FraudPrediction from './pages/FraudPrediction';

function App() {
  return (
    <Router>
      <div className="App">
        <Routes>
          <Route path="/" element={<Layout />}>
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="transactions" element={<Transactions />} />
            <Route path="upload" element={<Upload />} />
            <Route path="ml-training" element={<MLTraining />} />
            <Route path="fraud-prediction" element={<FraudPrediction />} />
            <Route path="fraud-alerts" element={<FraudAlerts />} />
            <Route path="reports" element={<Reports />} />
          </Route>
        </Routes>
      </div>
    </Router>
  );
}

export default App;