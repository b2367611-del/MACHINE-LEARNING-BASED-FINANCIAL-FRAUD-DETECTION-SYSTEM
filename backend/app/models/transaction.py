from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional, List
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_pydantic_core_schema__(cls, _source_type, _handler):
        from pydantic_core import core_schema
        return core_schema.json_or_python_schema(
            json_schema=core_schema.str_schema(),
            python_schema=core_schema.union_schema([
                core_schema.is_instance_schema(ObjectId),
                core_schema.chain_schema([
                    core_schema.str_schema(),
                    core_schema.no_info_plain_validator_function(cls.validate),
                ])
            ]),
            serialization=core_schema.plain_serializer_function_ser_schema(
                lambda x: str(x)
            ),
        )

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

class TransactionBase(BaseModel):
    amount: float = Field(..., description="Transaction amount")
    merchant_id: str = Field(..., description="Merchant identifier")
    merchant_category: str = Field(..., description="Merchant category code")
    location: str = Field(..., description="Transaction location")
    device_id: Optional[str] = Field(None, description="Device identifier")
    ip_address: Optional[str] = Field(None, description="IP address")
    user_id: str = Field(..., description="User identifier")
    account_id: str = Field(..., description="Account identifier")
    transaction_type: str = Field(..., description="Type of transaction")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class TransactionCreate(TransactionBase):
    pass

class TransactionUpdate(BaseModel):
    amount: Optional[float] = None
    merchant_id: Optional[str] = None
    merchant_category: Optional[str] = None
    location: Optional[str] = None
    device_id: Optional[str] = None
    ip_address: Optional[str] = None
    transaction_type: Optional[str] = None

class Transaction(TransactionBase):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    is_fraud: bool = Field(default=False, description="Fraud flag")
    fraud_score: float = Field(default=0.0, description="Fraud probability score")
    fraud_reasons: List[str] = Field(default=[], description="Reasons for fraud detection")
    processed_at: Optional[datetime] = Field(None, description="Processing timestamp")
    
    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {ObjectId: str}
    }

class TransactionResponse(BaseModel):
    id: str
    amount: float
    merchant_id: str
    merchant_category: str
    location: str
    device_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_id: str
    account_id: str
    transaction_type: str
    timestamp: datetime
    is_fraud: Optional[bool] = False
    fraud_score: Optional[float] = 0.0
    fraud_reasons: Optional[List[str]] = []
    processed_at: Optional[datetime] = None