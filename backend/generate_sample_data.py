# Fraud Detection Sample Data

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_sample_data(num_transactions=1000, fraud_rate=0.05):
    """Generate sample transaction data for testing"""
    
    # Sample merchants and categories
    merchants = [
        "WALMART_STORE_001", "TARGET_RETAIL_002", "AMAZON_ONLINE_003",
        "STARBUCKS_CAFE_004", "SHELL_GAS_005", "MCDONALDS_006",
        "BEST_BUY_007", "HOME_DEPOT_008", "CVS_PHARMACY_009",
        "KROGER_GROCERY_010", "APPLE_STORE_011", "NIKE_RETAIL_012"
    ]
    
    categories = [
        "GROCERY", "RETAIL", "GAS_STATION", "RESTAURANT", "PHARMACY",
        "ELECTRONICS", "CLOTHING", "ONLINE", "HOME_IMPROVEMENT", "ENTERTAINMENT"
    ]
    
    locations = [
        "NEW_YORK_NY", "LOS_ANGELES_CA", "CHICAGO_IL", "HOUSTON_TX",
        "PHOENIX_AZ", "PHILADELPHIA_PA", "SAN_ANTONIO_TX", "SAN_DIEGO_CA",
        "DALLAS_TX", "SAN_JOSE_CA", "AUSTIN_TX", "JACKSONVILLE_FL"
    ]
    
    transaction_types = ["PURCHASE", "WITHDRAWAL", "TRANSFER", "PAYMENT"]
    
    # Generate base data
    data = []
    start_date = datetime.now() - timedelta(days=30)
    
    for i in range(num_transactions):
        # Generate timestamp (more fraud at night)
        hours = np.random.normal(14, 6)  # Peak around 2 PM
        hours = max(0, min(23, int(hours)))
        timestamp = start_date + timedelta(
            days=random.randint(0, 29),
            hours=hours,
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59)
        )
        
        # Generate user and account IDs
        user_id = f"USER_{random.randint(1000, 9999):04d}"
        account_id = f"ACC_{random.randint(100000, 999999):06d}"
        
        # Generate transaction details
        merchant_id = random.choice(merchants)
        merchant_category = random.choice(categories)
        location = random.choice(locations)
        transaction_type = random.choice(transaction_types)
        
        # Generate device and IP info
        device_id = f"DEV_{random.randint(10000, 99999):05d}"
        ip_address = f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"
        
        # Generate amount (normal distribution with some outliers)
        if random.random() < 0.95:  # Normal transactions
            amount = np.random.lognormal(mean=4, sigma=1)  # Log-normal distribution
            amount = round(max(1, min(5000, amount)), 2)
        else:  # Outlier transactions
            amount = round(random.uniform(5000, 50000), 2)
        
        # Determine if this should be fraud
        is_fraud = random.random() < fraud_rate
        
        # Adjust fraud characteristics
        if is_fraud:
            # Fraud transactions tend to be:
            # - Higher amounts
            # - At unusual hours
            # - Round numbers
            # - From certain high-risk merchants
            
            if random.random() < 0.6:  # 60% chance of high amount
                amount = round(random.uniform(10000, 100000), 2)
            
            if random.random() < 0.4:  # 40% chance of unusual hour
                hours = random.choice([0, 1, 2, 3, 4, 5, 22, 23])
                timestamp = timestamp.replace(hour=hours)
            
            if random.random() < 0.3:  # 30% chance of round amount
                amount = round(amount / 1000) * 1000
        
        data.append({
            'user_id': user_id,
            'account_id': account_id,
            'amount': amount,
            'merchant_id': merchant_id,
            'merchant_category': merchant_category,
            'location': location,
            'device_id': device_id,
            'ip_address': ip_address,
            'transaction_type': transaction_type,
            'timestamp': timestamp,
            'is_fraud': is_fraud
        })
    
    return pd.DataFrame(data)

if __name__ == "__main__":
    # Generate sample data
    df = generate_sample_data(num_transactions=2000, fraud_rate=0.08)
    
    # Save to CSV
    df.to_csv('sample_transactions.csv', index=False)
    
    print(f"Generated {len(df)} transactions")
    print(f"Fraud transactions: {df['is_fraud'].sum()}")
    print(f"Fraud rate: {df['is_fraud'].mean():.2%}")
    print(f"Saved to sample_transactions.csv")