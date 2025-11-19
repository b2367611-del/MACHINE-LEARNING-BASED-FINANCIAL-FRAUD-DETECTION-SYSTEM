from fastapi import APIRouter, HTTPException, UploadFile, File, Query
from typing import List, Optional
import pandas as pd
import io
from datetime import datetime
from bson import ObjectId

from ..models.transaction import Transaction, TransactionCreate, TransactionResponse
from ..database import get_database

router = APIRouter()

def map_transaction_schema(df: pd.DataFrame) -> pd.DataFrame:
    """
    Map different CSV schemas to our standard transaction schema
    Supports both our internal schema and fraudTest.csv schema
    """
    df_mapped = df.copy()
    
    # Schema mapping dictionary
    column_mappings = {
        # FraudTest.csv schema mappings
        'amt': 'amount',
        'merchant': 'merchant_id', 
        'category': 'merchant_category',
        'city': 'location',  # Use city as location
        'trans_num': 'transaction_id',
        'trans_date_trans_time': 'timestamp',
        'cc_num': 'account_id',  # Use credit card as account
        
        # Add user_id and transaction_type for fraudTest.csv
        'first': 'first_name',  # Keep for generating user_id
        'last': 'last_name',    # Keep for generating user_id
    }
    
    # Apply column mappings
    for old_col, new_col in column_mappings.items():
        if old_col in df_mapped.columns and new_col not in df_mapped.columns:
            df_mapped[new_col] = df_mapped[old_col]
    
    # Generate missing required columns for fraudTest.csv
    if 'first' in df.columns and 'last' in df.columns:
        # Create user_id from first and last name
        df_mapped['user_id'] = (df['first'] + '_' + df['last']).str.replace(' ', '_')
    elif 'user_id' not in df_mapped.columns:
        df_mapped['user_id'] = 'USER_' + df_mapped.index.astype(str)
    
    if 'transaction_type' not in df_mapped.columns:
        df_mapped['transaction_type'] = 'purchase'  # Default to purchase
    
    if 'device_id' not in df_mapped.columns and 'trans_num' in df.columns:
        # Use transaction number as device reference
        df_mapped['device_id'] = 'DEV_' + df['trans_num'].astype(str).str[-4:]
    
    # Handle timestamp conversion
    if 'trans_date_trans_time' in df.columns:
        try:
            df_mapped['timestamp'] = pd.to_datetime(df['trans_date_trans_time'])
        except:
            df_mapped['timestamp'] = datetime.utcnow()
    elif 'timestamp' not in df_mapped.columns:
        df_mapped['timestamp'] = datetime.utcnow()
    
    # Ensure account_id exists
    if 'account_id' not in df_mapped.columns and 'cc_num' in df.columns:
        df_mapped['account_id'] = 'ACC_' + df['cc_num'].astype(str)
    elif 'account_id' not in df_mapped.columns:
        df_mapped['account_id'] = 'ACC_' + df_mapped.index.astype(str)
    
    return df_mapped

@router.post("/upload", response_model=List[TransactionResponse])
async def upload_transactions(
    file: UploadFile = File(...)
):
    """Upload and process transaction CSV/Excel file"""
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
        
        # Auto-detect and map schema
        df_mapped = map_transaction_schema(df)
        
        # Validate required columns after mapping
        required_columns = ['amount', 'merchant_id', 'merchant_category', 'location', 'user_id', 'account_id', 'transaction_type']
        missing_columns = [col for col in required_columns if col not in df_mapped.columns]
        
        if missing_columns:
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required columns after mapping: {', '.join(missing_columns)}"
            )
        
        # Clean and preprocess data
        df = df_mapped.dropna(subset=required_columns)  # Remove rows with missing required data
        df = df.drop_duplicates()  # Remove duplicates
        
        # Convert timestamp if present
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        else:
            df['timestamp'] = datetime.utcnow()
        
        # Clear existing transactions first (as per user requirement)
        db = get_database()
        
        # Delete all existing transactions
        delete_result = await db.transactions.delete_many({})
        print(f"Cleared {delete_result.deleted_count} existing transactions from database")
        
        # Process new transactions using bulk operations for efficiency
        transaction_documents = []
        
        for _, row in df.iterrows():
            transaction_data = {
                'amount': float(row['amount']),
                'merchant_id': str(row['merchant_id']),
                'merchant_category': str(row['merchant_category']),
                'location': str(row['location']),
                'user_id': str(row['user_id']),
                'account_id': str(row['account_id']),
                'transaction_type': str(row['transaction_type']),
                'timestamp': row['timestamp'] if isinstance(row['timestamp'], datetime) else datetime.utcnow(),
                'device_id': str(row.get('device_id', '')),
                'ip_address': str(row.get('ip_address', '')),
                # Handle fraud-related fields
                'is_fraud': bool(row.get('is_fraud', False)) if 'is_fraud' in row else False,
                'fraud_score': float(row.get('fraud_score', 0.0)) if 'fraud_score' in row else 0.0,
                'fraud_reasons': [],
                'processed_at': None,
            }
            transaction_documents.append(transaction_data)
        
        # Bulk insert all transactions at once
        print(f"Inserting {len(transaction_documents)} transactions in bulk...")
        result = await db.transactions.insert_many(transaction_documents)
        print(f"Successfully inserted {len(result.inserted_ids)} transactions")
        
        # Return transaction responses (simplified for performance)
        transactions = []
        for i, doc in enumerate(transaction_documents):
            transaction_response = TransactionResponse(
                id=str(result.inserted_ids[i]),
                **{k: v for k, v in doc.items()}
            )
            transactions.append(transaction_response)
        
        return transactions
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing file: {str(e)}")

@router.get("/", response_model=List[TransactionResponse])
async def get_transactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    fraud_only: bool = Query(False)
):
    """Get transactions with pagination and filtering"""
    db = get_database()
    
    # Build query
    query = {}
    if fraud_only:
        query["is_fraud"] = True
    
    # Get transactions
    cursor = db.transactions.find(query).skip(skip).limit(limit).sort("timestamp", -1)
    transactions = await cursor.to_list(length=limit)
    
    return [
        TransactionResponse(
            id=str(transaction["_id"]),
            **{k: v for k, v in transaction.items() if k != "_id"}
        )
        for transaction in transactions
    ]

@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: str
):
    """Get specific transaction by ID"""
    db = get_database()
    
    try:
        transaction = await db.transactions.find_one({"_id": ObjectId(transaction_id)})
        if not transaction:
            raise HTTPException(status_code=404, detail="Transaction not found")
        
        return TransactionResponse(
            id=str(transaction["_id"]),
            **{k: v for k, v in transaction.items() if k != "_id"}
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid transaction ID")

@router.delete("/{transaction_id}")
async def delete_transaction(
    transaction_id: str
):
    """Delete transaction"""
    
    db = get_database()
    
    try:
        result = await db.transactions.delete_one({"_id": ObjectId(transaction_id)})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Transaction not found")
        
        return {"message": "Transaction deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid transaction ID")

@router.get("/stats/summary")
async def get_transaction_stats():
    """Get transaction summary statistics"""
    db = get_database()
    
    # Aggregation pipeline
    pipeline = [
        {
            "$group": {
                "_id": None,
                "total_transactions": {"$sum": 1},
                "total_amount": {"$sum": "$amount"},
                "fraud_transactions": {"$sum": {"$cond": ["$is_fraud", 1, 0]}},
                "fraud_amount": {"$sum": {"$cond": ["$is_fraud", "$amount", 0]}},
                "avg_fraud_score": {"$avg": "$fraud_score"}
            }
        }
    ]
    
    result = await db.transactions.aggregate(pipeline).to_list(length=1)
    
    if result:
        stats = result[0]
        fraud_rate = (stats["fraud_transactions"] / stats["total_transactions"]) * 100 if stats["total_transactions"] > 0 else 0
        
        return {
            "total_transactions": stats["total_transactions"],
            "total_amount": stats["total_amount"],
            "fraud_transactions": stats["fraud_transactions"],
            "fraud_amount": stats["fraud_amount"],
            "fraud_rate": fraud_rate,
            "avg_fraud_score": stats.get("avg_fraud_score", 0)
        }
    
    return {
        "total_transactions": 0,
        "total_amount": 0,
        "fraud_transactions": 0,
        "fraud_amount": 0,
        "fraud_rate": 0,
        "avg_fraud_score": 0
    }