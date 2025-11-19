# Banking Fraud Detection Frontend

A modern React TypeScript frontend for the Banking Fraud Detection System.

## Features

- **Dashboard**: Real-time fraud analytics and statistics
- **Data Upload**: CSV file upload with automatic processing
- **ML Training**: Train fraud detection models with your data
- **Fraud Prediction**: Predict fraud on new transaction data
- **Transactions**: View and manage transaction records
- **Fraud Alerts**: Monitor fraud alerts and notifications
- **Reports**: Generate PDF and Excel reports

## Technology Stack

- React 18 with TypeScript
- Tailwind CSS for styling
- Axios for API communication
- React Router for navigation
- Chart.js for visualizations (ready for implementation)

## Prerequisites

Before running the frontend, ensure you have:

1. **Node.js** (v16 or higher) installed
2. **npm** or **yarn** package manager
3. **Backend API** running on `http://localhost:8000`

## Installation

1. **Install Node.js** (if not already installed):
   - Download from [https://nodejs.org/](https://nodejs.org/)
   - Install the LTS version

2. **Install dependencies**:
   ```bash
   cd frontend
   npm install
   ```

3. **Start the development server**:
   ```bash
   npm start
   ```

4. **Open your browser** to `http://localhost:3000`

## Project Structure

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/
│   │   ├── Layout.tsx
│   │   ├── Navbar.tsx
│   │   └── Sidebar.tsx
│   ├── pages/
│   │   ├── Dashboard.tsx
│   │   ├── Upload.tsx
│   │   ├── MLTraining.tsx
│   │   ├── FraudPrediction.tsx
│   │   ├── Transactions.tsx
│   │   ├── FraudAlerts.tsx
│   │   └── Reports.tsx
│   ├── services/
│   │   └── api.ts
│   ├── types/
│   │   └── index.ts
│   ├── App.tsx
│   ├── index.tsx
│   └── index.css
├── package.json
├── tailwind.config.js
└── tsconfig.json
```

## API Integration

The frontend communicates with the FastAPI backend through:

- **Transactions API**: Upload, view, and manage transactions
- **Fraud Detection API**: Train models and make predictions
- **Dashboard API**: Get analytics and statistics
- **Reports API**: Generate PDF/Excel reports

## Available Scripts

- `npm start`: Start development server
- `npm build`: Build for production
- `npm test`: Run tests
- `npm eject`: Eject from Create React App (not recommended)

## Usage

1. **Upload Data**: Go to "Upload Data" and select your CSV file
2. **Train Models**: Use "ML Training" to train fraud detection models
3. **View Dashboard**: Monitor fraud statistics and trends
4. **Make Predictions**: Use "Fraud Prediction" for new data analysis
5. **Generate Reports**: Create PDF/Excel reports in "Reports" section

## Troubleshooting

**If you encounter dependency errors:**
```bash
npm install --legacy-peer-deps
```

**If the API connection fails:**
- Ensure the backend is running on `http://localhost:8000`
- Check CORS settings in the backend
- Verify the proxy setting in package.json

**For TypeScript errors:**
- Ensure all dependencies are installed
- Check tsconfig.json configuration
- Restart the development server

## Development Notes

- The frontend uses a proxy configuration to connect to the backend API
- All API calls go through the services layer for better organization
- TypeScript interfaces are defined in the types folder
- Tailwind CSS provides utility-first styling
- The application is fully responsive and mobile-friendly

## Contributing

1. Follow TypeScript best practices
2. Use functional components with hooks
3. Implement proper error handling
4. Add loading states for async operations
5. Maintain consistent styling with Tailwind CSS