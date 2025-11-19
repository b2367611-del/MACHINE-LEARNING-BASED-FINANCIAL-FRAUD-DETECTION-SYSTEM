import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import xgboost as xgb
import pickle
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import logging

class FraudDetectionModel:
    def __init__(self):
        self.isolation_forest = None
        self.random_forest = None
        self.xgboost_model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = []
        self.is_trained = False
        
    def preprocess_features(self, df: pd.DataFrame, fit_encoders: bool = False) -> pd.DataFrame:
        """Extract and preprocess features for fraud detection"""
        features_df = df.copy()
        
        # Basic features
        features_df['amount'] = pd.to_numeric(features_df['amount'], errors='coerce')
        
        # Handle timestamp conversion properly
        try:
            timestamp_series = pd.to_datetime(features_df['timestamp'])
            features_df['hour'] = timestamp_series.dt.hour
            features_df['day_of_week'] = timestamp_series.dt.dayofweek
            features_df['is_weekend'] = features_df['day_of_week'].isin([5, 6]).astype(int)
            # Convert to Unix timestamp (int64) then to float64 for ML compatibility
            features_df['timestamp_numeric'] = timestamp_series.astype('int64').astype('float64') / 10**9
        except Exception as e:
            print(f"Warning: Error processing timestamp: {e}")
            # Fallback values if timestamp processing fails
            features_df['hour'] = 12  # Default noon
            features_df['day_of_week'] = 1  # Default Monday
            features_df['is_weekend'] = 0
            features_df['timestamp_numeric'] = 0.0
        
        # Categorical encoding
        categorical_columns = ['merchant_category', 'transaction_type', 'location']
        
        for col in categorical_columns:
            if col in features_df.columns:
                if fit_encoders:
                    self.label_encoders[col] = LabelEncoder()
                    features_df[f'{col}_encoded'] = self.label_encoders[col].fit_transform(
                        features_df[col].fillna('unknown')
                    )
                else:
                    if col in self.label_encoders:
                        # Handle unseen categories
                        known_categories = set(self.label_encoders[col].classes_)
                        features_df[col] = features_df[col].apply(
                            lambda x: x if x in known_categories else 'unknown'
                        )
                        features_df[f'{col}_encoded'] = self.label_encoders[col].transform(
                            features_df[col].fillna('unknown')
                        )
                    else:
                        features_df[f'{col}_encoded'] = 0
        
        # Advanced features
        self._add_advanced_features(features_df)
        
        # Select numerical features only
        numerical_features = [
            'amount', 'hour', 'day_of_week', 'is_weekend', 'timestamp_numeric',
            'merchant_category_encoded', 'location_encoded', 'transaction_type_encoded',
            'amount_zscore', 'transaction_frequency', 'amount_velocity',
            # Additional features from fraudTest.csv
            'lat', 'long', 'city_pop', 'merch_lat', 'merch_long', 'age',
            'distance_from_home', 'distance_from_last_transaction'
        ]
        
        # Filter existing columns
        self.feature_columns = [col for col in numerical_features if col in features_df.columns]
        
        # Ensure all features are numeric (float64) for ML compatibility
        result_df = features_df[self.feature_columns].fillna(0)
        for col in result_df.columns:
            result_df[col] = pd.to_numeric(result_df[col], errors='coerce').fillna(0).astype('float64')
        
        return result_df
    
    def _add_advanced_features(self, df: pd.DataFrame):
        """Add advanced features for better fraud detection"""
        # Amount Z-score (how unusual is this amount)
        amount_std = df['amount'].std()
        if amount_std > 0:
            df['amount_zscore'] = np.abs((df['amount'] - df['amount'].mean()) / amount_std).astype('float64')
        else:
            df['amount_zscore'] = 0.0
        
        # Transaction frequency features
        df['transaction_frequency'] = df.groupby('user_id')['user_id'].transform('count').astype('float64')
        
        # Amount velocity (how much spent in recent time)
        df['amount_velocity'] = df.groupby('user_id')['amount'].transform('sum').astype('float64')
        
        # Geographic features (if available from fraudTest.csv)
        if 'lat' in df.columns and 'long' in df.columns and 'merch_lat' in df.columns and 'merch_long' in df.columns:
            # Ensure lat/long are numeric
            for col in ['lat', 'long', 'merch_lat', 'merch_long']:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype('float64')
            
            # Distance from home to merchant
            df['distance_from_home'] = self._calculate_distance(
                df['lat'], df['long'], df['merch_lat'], df['merch_long']
            ).astype('float64')
        else:
            df['distance_from_home'] = 0.0
        
        # Distance from last transaction (simplified)
        if 'lat' in df.columns and 'long' in df.columns:
            df = df.sort_values(['user_id', 'timestamp'])
            df['prev_lat'] = df.groupby('user_id')['lat'].shift(1)
            df['prev_long'] = df.groupby('user_id')['long'].shift(1)
            df['distance_from_last_transaction'] = self._calculate_distance(
                df['lat'], df['long'], df['prev_lat'].fillna(df['lat']), df['prev_long'].fillna(df['long'])
            ).astype('float64')
        else:
            df['distance_from_last_transaction'] = 0.0
        
        # Age calculation (if DOB available)
        if 'dob' in df.columns:
            try:
                df['dob_parsed'] = pd.to_datetime(df['dob'], errors='coerce')
                current_date = datetime.now()
                age_days = (current_date - df['dob_parsed']).dt.days
                df['age'] = (age_days / 365.25).fillna(35).astype('float64')
            except Exception as e:
                print(f"Warning: Error calculating age: {e}")
                df['age'] = 35.0  # Default age
        else:
            df['age'] = 35.0  # Default age
        
        # Ensure city_pop is numeric if present
        if 'city_pop' in df.columns:
            df['city_pop'] = pd.to_numeric(df['city_pop'], errors='coerce').fillna(0).astype('float64')
    
    def _calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two points using Haversine formula"""
        try:
            # Ensure all inputs are numeric
            lat1 = pd.to_numeric(lat1, errors='coerce').fillna(0)
            lon1 = pd.to_numeric(lon1, errors='coerce').fillna(0)
            lat2 = pd.to_numeric(lat2, errors='coerce').fillna(0)
            lon2 = pd.to_numeric(lon2, errors='coerce').fillna(0)
            
            # Convert to radians
            lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
            
            # Haversine formula
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
            c = 2 * np.arcsin(np.sqrt(a))
            distance = 6371 * c  # Earth's radius in kilometers
            
            return pd.Series(distance).fillna(0).astype('float64')
        except Exception as e:
            print(f"Warning: Error calculating distance: {e}")
            return pd.Series([0.0] * len(lat1) if hasattr(lat1, '__len__') else [0.0]).astype('float64')
        
    def train_models(self, df: pd.DataFrame, target_column: str = 'is_fraud'):
        """Train all fraud detection models"""
        logging.info("Starting model training...")
        
        # Preprocess features
        X = self.preprocess_features(df, fit_encoders=True)
        
        if target_column in df.columns:
            y = df[target_column].astype(int)
            supervised = True
        else:
            supervised = False
            
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train Isolation Forest (unsupervised)
        self.isolation_forest = IsolationForest(
            contamination=0.1,  # Expect 10% fraud
            random_state=42,
            n_estimators=100
        )
        self.isolation_forest.fit(X_scaled)
        
        if supervised:
            # Split data for supervised learning
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Train Random Forest
            self.random_forest = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                max_depth=10,
                class_weight='balanced'
            )
            self.random_forest.fit(X_train, y_train)
            
            # Train XGBoost
            self.xgboost_model = xgb.XGBClassifier(
                n_estimators=100,
                random_state=42,
                max_depth=6,
                scale_pos_weight=len(y_train[y_train == 0]) / len(y_train[y_train == 1])
            )
            self.xgboost_model.fit(X_train, y_train)
            
            # Evaluate models
            metrics = self._evaluate_models(X_test, y_test)
            logging.info(f"Model training completed. Metrics: {metrics}")
            
        self.is_trained = True
        return True
    
    def predict_fraud(self, df: pd.DataFrame) -> Dict:
        """Predict fraud for new transactions"""
        if not self.is_trained:
            raise ValueError("Models not trained. Call train_models() first.")
        
        # Preprocess features
        X = self.preprocess_features(df, fit_encoders=False)
        X_scaled = self.scaler.transform(X)
        
        results = []
        
        for i, row in enumerate(X_scaled):
            row_reshaped = row.reshape(1, -1)
            
            # Isolation Forest prediction
            iso_score = self.isolation_forest.decision_function(row_reshaped)[0]
            iso_pred = self.isolation_forest.predict(row_reshaped)[0] == -1
            
            # Supervised model predictions
            rf_prob = 0.0
            xgb_prob = 0.0
            
            if self.random_forest:
                rf_prob = self.random_forest.predict_proba(row_reshaped)[0][1]
            
            if self.xgboost_model:
                xgb_prob = self.xgboost_model.predict_proba(row_reshaped)[0][1]
            
            # Ensemble scoring
            fraud_score = (
                (1 - iso_score) * 0.3 +  # Isolation forest (inverted)
                rf_prob * 0.35 +          # Random forest
                xgb_prob * 0.35           # XGBoost
            )
            
            # Determine fraud flag and reasons
            is_fraud = fraud_score > 0.5
            reasons = self._get_fraud_reasons(row, df.iloc[i], fraud_score)
            
            results.append({
                'fraud_score': float(fraud_score),
                'is_fraud': bool(is_fraud),
                'fraud_reasons': reasons,
                'model_scores': {
                    'isolation_forest': float(iso_score),
                    'random_forest': float(rf_prob),
                    'xgboost': float(xgb_prob)
                }
            })
        
        return results
    
    def _get_fraud_reasons(self, features, original_row, fraud_score) -> List[str]:
        """Generate explanations for fraud detection"""
        reasons = []
        
        # High amount
        if original_row.get('amount', 0) > 10000:
            reasons.append("High transaction amount")
        
        # Unusual time
        hour = original_row.get('hour', 12)
        if hour < 6 or hour > 22:
            reasons.append("Transaction at unusual hour")
        
        # High fraud score
        if fraud_score > 0.8:
            reasons.append("Very high fraud probability")
        elif fraud_score > 0.6:
            reasons.append("High fraud probability")
        
        # Weekend transaction
        if original_row.get('is_weekend', 0) == 1 and original_row.get('amount', 0) > 5000:
            reasons.append("Large weekend transaction")
        
        return reasons if reasons else ["Anomalous pattern detected"]
    
    def _evaluate_models(self, X_test, y_test) -> Dict:
        """Evaluate model performance"""
        metrics = {}
        
        if self.random_forest:
            rf_pred = self.random_forest.predict(X_test)
            metrics['random_forest'] = {
                'accuracy': accuracy_score(y_test, rf_pred),
                'precision': precision_score(y_test, rf_pred),
                'recall': recall_score(y_test, rf_pred),
                'f1_score': f1_score(y_test, rf_pred)
            }
        
        if self.xgboost_model:
            xgb_pred = self.xgboost_model.predict(X_test)
            metrics['xgboost'] = {
                'accuracy': accuracy_score(y_test, xgb_pred),
                'precision': precision_score(y_test, xgb_pred),
                'recall': recall_score(y_test, xgb_pred),
                'f1_score': f1_score(y_test, xgb_pred)
            }
        
        return metrics
    
    def save_models(self, path: str):
        """Save trained models to disk"""
        os.makedirs(path, exist_ok=True)
        
        model_data = {
            'isolation_forest': self.isolation_forest,
            'random_forest': self.random_forest,
            'xgboost_model': self.xgboost_model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_columns': self.feature_columns,
            'is_trained': self.is_trained
        }
        
        with open(os.path.join(path, 'fraud_models.pkl'), 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_models(self, path: str):
        """Load trained models from disk"""
        model_path = os.path.join(path, 'fraud_models.pkl')
        
        if not os.path.exists(model_path):
            return False
        
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.isolation_forest = model_data['isolation_forest']
        self.random_forest = model_data['random_forest']
        self.xgboost_model = model_data['xgboost_model']
        self.scaler = model_data['scaler']
        self.label_encoders = model_data['label_encoders']
        self.feature_columns = model_data['feature_columns']
        self.is_trained = model_data['is_trained']
        
        return True

# Global model instance
fraud_model = FraudDetectionModel()