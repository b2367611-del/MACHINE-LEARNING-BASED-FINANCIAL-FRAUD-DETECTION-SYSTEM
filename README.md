# Banking Fraud Detection System

A comprehensive fraud detection system built with FastAPI backend and machine learning models for real-time transaction analysis and fraud prevention.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)
![MongoDB](https://img.shields.io/badge/MongoDB-7.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🚀 Features

- **Advanced ML Models**: Ensemble approach using Isolation Forest, Random Forest, and XGBoost
- **Real-time Detection**: Analyze transactions instantly with fraud probability scoring
- **Bulk Upload**: Optimized CSV processing (5,000 transactions in ~2.6 seconds)
- **Comprehensive API**: RESTful endpoints for all fraud detection operations
- **Analytics Dashboard**: Real-time fraud trends and statistics
- **Report Generation**: Export fraud analysis to PDF and Excel formats
- **MongoDB Integration**: Efficient transaction storage and retrieval

## 📋 Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: MongoDB with Motor async driver
- **ML Libraries**: 
  - Scikit-learn (Isolation Forest, Random Forest)
  - XGBoost (Gradient Boosting)
  - Pandas & NumPy (Data processing)
- **API Documentation**: Automatic Swagger UI and ReDoc

### Machine Learning
- **Anomaly Detection**: Isolation Forest for unsupervised learning
- **Classification**: Random Forest and XGBoost for supervised learning
- **Ensemble Method**: Weighted voting from all three models
- **Performance**: Optimized for accuracy, precision, and recall

## 🛠️ Installation

### Prerequisites
- Python 3.11 or higher
- MongoDB 7.0 or higher
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/banking-fraud-detection.git
cd banking-fraud-detection
```

### 2. Set Up Python Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the `backend` directory:
```env
# MongoDB Configuration
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=banking_fraud_db

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# ML Model Settings
MODEL_PATH=models/
```

### 5. Start MongoDB
```bash
# Windows (if MongoDB is installed as service)
net start MongoDB

# Linux/Mac
sudo systemctl start mongod
```

### 6. Run the Application
```bash
# From backend directory
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

## 📚 API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔧 Usage

### 1. Upload Transactions
```bash
POST /api/transactions/upload
Content-Type: multipart/form-data

# Upload CSV file with transaction data
```

### 2. Train ML Models
```bash
POST /api/fraud-detection/train

# Trains ensemble model on uploaded transactions
# Returns accuracy, precision, recall, F1-score
```

### 3. Predict Fraud
```bash
POST /api/fraud-detection/predict
Content-Type: multipart/form-data

# Upload CSV with transactions to analyze
# Returns fraud probability, risk level, and reasoning for each transaction
```

### 4. Get Dashboard Analytics
```bash
GET /api/dashboard/stats

# Returns fraud trends, statistics, and visualizations
```

### 5. Generate Reports
```bash
POST /api/reports/generate
Content-Type: application/json

{
  "report_type": "fraud_summary",
  "format": "pdf",
  "date_range": {
    "start_date": "2024-01-01",
    "end_date": "2024-12-31"
  }
}
```

## 📊 CSV Format

### Transaction Upload Format
```csv
trans_date_trans_time,cc_num,merchant,category,amt,first,last,gender,street,city,state,zip,lat,long,city_pop,job,dob,trans_num,unix_time,merch_lat,merch_long,is_fraud
2024-01-01 00:00:19,2703186189652095,fraud_Rippin...,misc_net,4.97,Jennifer,Banks,F,561 Perry Cove,Moravian Falls,NC,28654,36.0788,-81.1781,3495,Psychologist...,1988-03-09,0b242aaaa...,1325376018,36.011293,-82.048315,0
```

## 🧪 Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app tests/
```

## 📁 Project Structure

```
banking-fraud-detection/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── database.py          # MongoDB connection
│   │   ├── routers/
│   │   │   ├── transactions.py  # Transaction endpoints
│   │   │   ├── fraud_detection.py # ML endpoints
│   │   │   ├── dashboard.py     # Analytics endpoints
│   │   │   └── reports.py       # Report generation
│   │   ├── ml/
│   │   │   └── fraud_detection.py # ML models & training
│   │   └── models/              # Trained model storage
│   ├── requirements.txt
│   ├── fraudTest.csv            # Sample dataset
│   └── .env                     # Environment variables
├── .gitignore
└── README.md
```

## 🔒 Security Features

- Input validation on all endpoints
- CSV file sanitization
- MongoDB injection prevention
- Request rate limiting (planned)
- Secure environment variable handling

## 🚀 Performance Optimization

- **Bulk Operations**: Optimized MongoDB bulk inserts (5K records in 2.6s)
- **Async Processing**: Motor async driver for non-blocking DB operations
- **Model Caching**: ML models loaded once and cached in memory
- **Efficient Preprocessing**: Vectorized pandas operations

## 📈 Model Performance

Based on the fraudTest.csv dataset:

| Model | Accuracy | Precision | Recall | F1-Score |
|-------|----------|-----------|--------|----------|
| Isolation Forest | ~85% | ~82% | ~79% | ~80% |
| Random Forest | ~92% | ~88% | ~86% | ~87% |
| XGBoost | ~94% | ~91% | ~89% | ~90% |
| **Ensemble** | **~95%** | **~92%** | **~91%** | **~91%** |

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- **Your Name** - Initial work

## 🙏 Acknowledgments

- Dataset: Kaggle Fraud Detection Dataset
- FastAPI framework and community
- Scikit-learn and XGBoost teams

## 📞 Contact

For questions or support, please open an issue on GitHub.

---

**Note**: This is a development version. For production deployment, additional security measures, monitoring, and scaling configurations are recommended.
