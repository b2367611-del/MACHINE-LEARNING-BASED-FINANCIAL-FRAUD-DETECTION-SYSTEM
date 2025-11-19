from fastapi import APIRouter, HTTPException
from typing import List, Dict
from datetime import datetime, timedelta
import pandas as pd

from ..models.fraud import DashboardStats, FraudTrend
from ..database import get_database

router = APIRouter()

@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats():
    """Get overall dashboard statistics"""
    db = get_database()
    
    # Transaction statistics
    total_transactions = await db.transactions.count_documents({})
    fraud_transactions = await db.transactions.count_documents({"is_fraud": True})
    
    # Amount statistics
    amount_pipeline = [
        {
            "$group": {
                "_id": None,
                "total_amount": {"$sum": "$amount"},
                "fraud_amount": {"$sum": {"$cond": ["$is_fraud", "$amount", 0]}}
            }
        }
    ]
    
    amount_result = await db.transactions.aggregate(amount_pipeline).to_list(length=1)
    total_amount = amount_result[0]["total_amount"] if amount_result else 0
    fraud_amount = amount_result[0]["fraud_amount"] if amount_result else 0
    
    # Alert statistics
    alerts_pending = await db.fraud_alerts.count_documents({"status": "pending"})
    alerts_confirmed = await db.fraud_alerts.count_documents({"status": "confirmed"})
    
    # Calculate fraud rate
    fraud_rate = (fraud_transactions / total_transactions * 100) if total_transactions > 0 else 0
    
    # Get model accuracy (simplified)
    model_accuracy = await get_model_accuracy()
    
    return DashboardStats(
        total_transactions=total_transactions,
        fraud_transactions=fraud_transactions,
        fraud_rate=round(fraud_rate, 2),
        total_amount=round(total_amount, 2),
        fraud_amount=round(fraud_amount, 2),
        alerts_pending=alerts_pending,
        alerts_confirmed=alerts_confirmed,
        model_accuracy=model_accuracy
    )

@router.get("/fraud-trends", response_model=List[FraudTrend])
async def get_fraud_trends(days: int = 30):
    """Get fraud trends over time"""
    db = get_database()
    
    # Calculate date range
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    # Aggregation pipeline for daily fraud trends
    pipeline = [
        {
            "$match": {
                "timestamp": {"$gte": start_date, "$lte": end_date}
            }
        },
        {
            "$group": {
                "_id": {
                    "date": {"$dateToString": {"format": "%Y-%m-%d", "date": "$timestamp"}}
                },
                "total_transactions": {"$sum": 1},
                "fraud_transactions": {"$sum": {"$cond": ["$is_fraud", 1, 0]}}
            }
        },
        {
            "$sort": {"_id.date": 1}
        }
    ]
    
    results = await db.transactions.aggregate(pipeline).to_list(length=None)
    
    trends = []
    for result in results:
        date = result["_id"]["date"]
        total = result["total_transactions"]
        fraud = result["fraud_transactions"]
        fraud_rate = (fraud / total * 100) if total > 0 else 0
        
        trends.append(FraudTrend(
            date=date,
            total_transactions=total,
            fraud_transactions=fraud,
            fraud_rate=round(fraud_rate, 2)
        ))
    
    return trends

@router.get("/top-fraud-merchants")
async def get_top_fraud_merchants(limit: int = 10):
    """Get merchants with highest fraud rates"""
    db = get_database()
    
    pipeline = [
        {
            "$group": {
                "_id": "$merchant_id",
                "total_transactions": {"$sum": 1},
                "fraud_transactions": {"$sum": {"$cond": ["$is_fraud", 1, 0]}},
                "total_amount": {"$sum": "$amount"},
                "fraud_amount": {"$sum": {"$cond": ["$is_fraud", "$amount", 0]}}
            }
        },
        {
            "$match": {"total_transactions": {"$gte": 5}}  # Only merchants with at least 5 transactions
        },
        {
            "$addFields": {
                "fraud_rate": {"$multiply": [{"$divide": ["$fraud_transactions", "$total_transactions"]}, 100]}
            }
        },
        {
            "$sort": {"fraud_rate": -1}
        },
        {
            "$limit": limit
        }
    ]
    
    results = await db.transactions.aggregate(pipeline).to_list(length=limit)
    
    return [
        {
            "merchant_id": result["_id"],
            "total_transactions": result["total_transactions"],
            "fraud_transactions": result["fraud_transactions"],
            "fraud_rate": round(result["fraud_rate"], 2),
            "total_amount": round(result["total_amount"], 2),
            "fraud_amount": round(result["fraud_amount"], 2)
        }
        for result in results
    ]

@router.get("/fraud-by-category")
async def get_fraud_by_category():
    """Get fraud distribution by merchant category"""
    db = get_database()
    
    pipeline = [
        {
            "$group": {
                "_id": "$merchant_category",
                "total_transactions": {"$sum": 1},
                "fraud_transactions": {"$sum": {"$cond": ["$is_fraud", 1, 0]}},
                "total_amount": {"$sum": "$amount"},
                "fraud_amount": {"$sum": {"$cond": ["$is_fraud", "$amount", 0]}}
            }
        },
        {
            "$addFields": {
                "fraud_rate": {"$multiply": [{"$divide": ["$fraud_transactions", "$total_transactions"]}, 100]}
            }
        },
        {
            "$sort": {"fraud_rate": -1}
        }
    ]
    
    results = await db.transactions.aggregate(pipeline).to_list(length=None)
    
    return [
        {
            "category": result["_id"],
            "total_transactions": result["total_transactions"],
            "fraud_transactions": result["fraud_transactions"],
            "fraud_rate": round(result["fraud_rate"], 2),
            "total_amount": round(result["total_amount"], 2),
            "fraud_amount": round(result["fraud_amount"], 2)
        }
        for result in results
    ]

@router.get("/recent-fraud-alerts")
async def get_recent_fraud_alerts(limit: int = 10):
    """Get recent fraud alerts with transaction details"""
    db = get_database()
    
    # Get recent alerts
    alerts = await db.fraud_alerts.find({}).sort("created_at", -1).limit(limit).to_list(length=limit)
    
    alert_details = []
    for alert in alerts:
        # Get transaction details
        from bson import ObjectId
        transaction = await db.transactions.find_one({"_id": ObjectId(alert["transaction_id"])})
        
        alert_details.append({
            "alert_id": str(alert["_id"]),
            "transaction_id": alert["transaction_id"],
            "user_id": alert["user_id"],
            "amount": transaction.get("amount", 0) if transaction else 0,
            "merchant_id": transaction.get("merchant_id", "Unknown") if transaction else "Unknown",
            "severity": alert["severity"],
            "fraud_score": alert["fraud_score"],
            "fraud_reasons": alert["fraud_reasons"],
            "status": alert["status"],
            "created_at": alert["created_at"]
        })
    
    return alert_details

async def get_model_accuracy() -> float:
    """Get current model accuracy (simplified calculation)"""
    db = get_database()
    
    # Get recent metrics if available
    recent_metrics = await db.model_metrics.find({}).sort("evaluation_date", -1).limit(1).to_list(length=1)
    
    if recent_metrics:
        return recent_metrics[0].get("accuracy", 0.85)
    
    # Default accuracy for demo
    return 0.85