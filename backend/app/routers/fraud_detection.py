from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile, File
from typing import List
import pandas as pd
import io
from datetime import datetime

from ..models.transaction import TransactionResponse
from ..models.fraud import FraudAlert
from ..database import get_database
from ..ml.fraud_detection import fraud_model

router = APIRouter()

@router.post("/analyze-transaction/{transaction_id}")
async def analyze_transaction(transaction_id: str):
    """Analyze a specific transaction for fraud"""
    db = get_database()
    
    from bson import ObjectId
    
    # Get transaction
    transaction = await db.transactions.find_one({"_id": ObjectId(transaction_id)})
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    # Convert to DataFrame for ML processing
    df = pd.DataFrame([transaction])
    
    try:
        # Predict fraud
        if not fraud_model.is_trained:
            # For demo purposes, use simple rules if model not trained
            fraud_results = _simple_fraud_check(transaction)
        else:
            fraud_results = fraud_model.predict_fraud(df)[0]
        
        # Update transaction with fraud analysis
        update_data = {
            'is_fraud': fraud_results['is_fraud'],
            'fraud_score': fraud_results['fraud_score'],
            'fraud_reasons': fraud_results['fraud_reasons'],
            'processed_at': datetime.utcnow()
        }
        
        await db.transactions.update_one(
            {"_id": ObjectId(transaction_id)},
            {"$set": update_data}
        )
        
        # Create fraud alert if flagged
        if fraud_results['is_fraud']:
            alert_data = {
                'transaction_id': transaction_id,
                'user_id': transaction['user_id'],
                'alert_type': 'automated_detection',
                'severity': _get_severity(fraud_results['fraud_score']),
                'fraud_score': fraud_results['fraud_score'],
                'fraud_reasons': fraud_results['fraud_reasons'],
                'status': 'pending',
                'created_at': datetime.utcnow()
            }
            await db.fraud_alerts.insert_one(alert_data)
        
        return {
            'transaction_id': transaction_id,
            'is_fraud': fraud_results['is_fraud'],
            'fraud_score': fraud_results['fraud_score'],
            'fraud_reasons': fraud_results['fraud_reasons'],
            'model_scores': fraud_results.get('model_scores', {})
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing transaction: {str(e)}")

@router.post("/batch-analyze")
async def batch_analyze_transactions(
    background_tasks: BackgroundTasks,
    limit: int = 1000
):
    """Analyze multiple transactions for fraud in the background"""
    
    background_tasks.add_task(run_batch_analysis, limit)
    
    return {"message": f"Batch fraud analysis started for up to {limit} transactions"}

async def run_batch_analysis(limit: int):
    """Background task to analyze transactions"""
    db = get_database()
    
    # Get unprocessed transactions
    transactions = await db.transactions.find(
        {"processed_at": {"$exists": False}}
    ).limit(limit).to_list(length=limit)
    
    if not transactions:
        return
    
    # Convert to DataFrame
    df = pd.DataFrame(transactions)
    
    try:
        if fraud_model.is_trained:
            fraud_results = fraud_model.predict_fraud(df)
        else:
            # Use simple rules for each transaction
            fraud_results = [_simple_fraud_check(t) for t in transactions]
        
        # Update transactions and create alerts
        for i, transaction in enumerate(transactions):
            result = fraud_results[i]
            
            # Update transaction
            await db.transactions.update_one(
                {"_id": transaction["_id"]},
                {"$set": {
                    'is_fraud': result['is_fraud'],
                    'fraud_score': result['fraud_score'],
                    'fraud_reasons': result['fraud_reasons'],
                    'processed_at': datetime.utcnow()
                }}
            )
            
            # Create fraud alert if needed
            if result['is_fraud']:
                alert_data = {
                    'transaction_id': str(transaction["_id"]),
                    'user_id': transaction['user_id'],
                    'alert_type': 'automated_detection',
                    'severity': _get_severity(result['fraud_score']),
                    'fraud_score': result['fraud_score'],
                    'fraud_reasons': result['fraud_reasons'],
                    'status': 'pending',
                    'created_at': datetime.utcnow()
                }
                await db.fraud_alerts.insert_one(alert_data)
    
    except Exception as e:
        print(f"Error in batch analysis: {str(e)}")

@router.post("/train-from-csv")
async def train_model_from_csv(
    file: UploadFile = File(...)
):
    """Upload a CSV file with fraud labels and train the model on it (70/30 split)"""
    
    if not file.filename.endswith(('.csv', '.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="Only CSV and Excel files are supported")
    
    try:
        # Read file content
        content = await file.read()
        
        # Parse file based on extension  
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.StringIO(content.decode('utf-8')))
        else:
            df = pd.read_excel(io.BytesIO(content))
        
        # Import the schema mapping function from transactions router
        from .transactions import map_transaction_schema
        
        # Map schema to our standard format
        df_mapped = map_transaction_schema(df)
        
        # Check if fraud labels exist
        if 'is_fraud' not in df_mapped.columns:
            raise HTTPException(
                status_code=400, 
                detail="Training data must contain 'is_fraud' column with labels (True/False or 1/0)"
            )
        
        # Validate required columns
        required_columns = ['amount', 'merchant_id', 'merchant_category', 'location', 'user_id', 'account_id', 'is_fraud']
        missing_columns = [col for col in required_columns if col not in df_mapped.columns]
        
        if missing_columns:
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required columns: {', '.join(missing_columns)}"
            )
        
        print(f"Training model on {len(df_mapped)} transactions from uploaded CSV...")
        
        # Train the model (it will do 70/30 split internally)
        fraud_model.train_models(df_mapped, target_column='is_fraud')
        
        # Get training statistics
        fraud_count = df_mapped['is_fraud'].sum()
        normal_count = len(df_mapped) - fraud_count
        
        return {
            "message": "Model trained successfully on uploaded CSV data",
            "training_stats": {
                "total_transactions": len(df_mapped),
                "fraud_transactions": int(fraud_count),
                "normal_transactions": int(normal_count),
                "fraud_percentage": round((fraud_count / len(df_mapped)) * 100, 2),
                "file_name": file.filename
            },
            "model_info": {
                "model_trained": True,
                "training_source": "uploaded_csv"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error training model: {str(e)}")

@router.post("/predict-csv")
async def predict_fraud_from_csv(
    file: UploadFile = File(...)
):
    """Upload a CSV file and get fraud predictions using the trained model"""
    
    if not file.filename.endswith(('.csv', '.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="Only CSV and Excel files are supported")
    
    if not fraud_model.is_trained:
        raise HTTPException(
            status_code=400, 
            detail="Model not trained yet. Please train the model first using /train-from-csv endpoint with labeled data."
        )
    
    try:
        # Read file content
        content = await file.read()
        
        # Parse file based on extension
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.StringIO(content.decode('utf-8')))
        else:
            df = pd.read_excel(io.BytesIO(content))
        
        # Import the schema mapping function from transactions router
        from .transactions import map_transaction_schema
        
        # Map schema to our standard format
        df_mapped = map_transaction_schema(df)
        
        # Validate required columns for prediction
        required_columns = ['amount', 'merchant_id', 'merchant_category', 'location', 'user_id', 'account_id']
        missing_columns = [col for col in required_columns if col not in df_mapped.columns]
        
        if missing_columns:
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required columns after mapping: {', '.join(missing_columns)}"
            )
        
        # Get fraud predictions using trained model
        fraud_results = fraud_model.predict_fraud(df_mapped)
        
        # Prepare response with original data and predictions
        results = []
        for i, (_, row) in enumerate(df_mapped.iterrows()):
            result = fraud_results[i]
            
            # Include original transaction data with prediction
            transaction_result = {
                "row_number": i + 1,
                "transaction_data": {
                    "amount": float(row['amount']),
                    "merchant_id": str(row['merchant_id']),
                    "merchant_category": str(row['merchant_category']),
                    "location": str(row['location']),
                    "user_id": str(row['user_id']),
                    "account_id": str(row['account_id']),
                    "transaction_type": str(row.get('transaction_type', 'purchase')),
                    "timestamp": str(row.get('timestamp', ''))
                },
                "fraud_prediction": {
                    "is_fraud": result['is_fraud'],
                    "fraud_score": result['fraud_score'],
                    "fraud_reasons": result['fraud_reasons'],
                    "risk_level": _get_risk_level(result['fraud_score']),
                    "model_scores": result.get('model_scores', {})
                }
            }
            results.append(transaction_result)
        
        # Summary statistics
        total_transactions = len(results)
        fraud_transactions = sum(1 for r in results if r['fraud_prediction']['is_fraud'])
        fraud_rate = (fraud_transactions / total_transactions) * 100 if total_transactions > 0 else 0
        avg_fraud_score = sum(r['fraud_prediction']['fraud_score'] for r in results) / total_transactions if total_transactions > 0 else 0
        
        return {
            "summary": {
                "total_transactions": total_transactions,
                "fraud_transactions": fraud_transactions,
                "normal_transactions": total_transactions - fraud_transactions,
                "fraud_rate_percentage": round(fraud_rate, 2),
                "average_fraud_score": round(avg_fraud_score, 4),
                "high_risk_transactions": sum(1 for r in results if r['fraud_prediction']['fraud_score'] >= 0.7),
                "medium_risk_transactions": sum(1 for r in results if 0.3 <= r['fraud_prediction']['fraud_score'] < 0.7),
                "low_risk_transactions": sum(1 for r in results if r['fraud_prediction']['fraud_score'] < 0.3)
            },
            "predictions": results,
            "model_info": {
                "model_trained": fraud_model.is_trained,
                "prediction_method": "ML Model",
                "prediction_timestamp": datetime.utcnow().isoformat(),
                "file_processed": file.filename
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")



@router.get("/alerts", response_model=List[dict])
async def get_fraud_alerts(
    status: str = "pending",
    limit: int = 100
):
    """Get fraud alerts"""
    db = get_database()
    
    query = {}
    if status != "all":
        query["status"] = status
    
    alerts = await db.fraud_alerts.find(query).limit(limit).sort("created_at", -1).to_list(length=limit)
    
    return [
        {
            "id": str(alert["_id"]),
            "transaction_id": alert["transaction_id"],
            "user_id": alert["user_id"],
            "alert_type": alert["alert_type"],
            "severity": alert["severity"],
            "fraud_score": alert["fraud_score"],
            "fraud_reasons": alert["fraud_reasons"],
            "status": alert["status"],
            "created_at": alert["created_at"],
            "resolved_at": alert.get("resolved_at"),
            "resolved_by": alert.get("resolved_by"),
            "notes": alert.get("notes")
        }
        for alert in alerts
    ]

@router.put("/alerts/{alert_id}/resolve")
async def resolve_fraud_alert(
    alert_id: str,
    action: str,  # "confirm" or "dismiss"
    notes: str = ""
):
    """Resolve a fraud alert"""
    from bson import ObjectId
    
    if action not in ["confirm", "dismiss"]:
        raise HTTPException(status_code=400, detail="Action must be 'confirm' or 'dismiss'")
    
    db = get_database()
    
    update_data = {
        "status": "confirmed" if action == "confirm" else "dismissed",
        "resolved_at": datetime.utcnow(),
        "resolved_by": "system",  # No user auth, so use system
        "notes": notes
    }
    
    result = await db.fraud_alerts.update_one(
        {"_id": ObjectId(alert_id)},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return {"message": f"Alert {action}ed successfully"}

def _simple_fraud_check(transaction) -> dict:
    """Simple rule-based fraud detection for when ML model is not trained"""
    fraud_score = 0.0
    reasons = []
    
    amount = transaction.get('amount', 0)
    
    # High amount
    if amount > 10000:
        fraud_score += 0.4
        reasons.append("High transaction amount")
    
    # Very high amount
    if amount > 50000:
        fraud_score += 0.3
        reasons.append("Very high transaction amount")
    
    # Unusual time (simplified check)
    timestamp = transaction.get('timestamp', datetime.utcnow())
    if isinstance(timestamp, str):
        timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
    hour = timestamp.hour
    
    if hour < 6 or hour > 22:
        fraud_score += 0.2
        reasons.append("Transaction at unusual hour")
    
    # Round transaction amounts (potential indicator)
    if amount % 1000 == 0 and amount > 5000:
        fraud_score += 0.1
        reasons.append("Round transaction amount")
    
    is_fraud = fraud_score > 0.5
    
    if not reasons:
        reasons = ["Normal transaction pattern"]
    
    return {
        'fraud_score': min(fraud_score, 1.0),
        'is_fraud': is_fraud,
        'fraud_reasons': reasons,
        'model_scores': {
            'rule_based': fraud_score
        }
    }

def _get_severity(fraud_score: float) -> str:
    """Determine alert severity based on fraud score"""
    if fraud_score >= 0.9:
        return "critical"
    elif fraud_score >= 0.7:
        return "high"
    elif fraud_score >= 0.5:
        return "medium"
    else:
        return "low"

def _get_risk_level(fraud_score: float) -> str:
    """Determine risk level based on fraud score"""
    if fraud_score >= 0.7:
        return "high"
    elif fraud_score >= 0.3:
        return "medium"
    else:
        return "low"