# forecasting/data_loader.py
import pandas as pd
from datetime import datetime, timedelta
import random

def generate_sample_data():
    """Generate sample blood demand data for training"""
    data = []
    blood_types = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']
    
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 3, 31)
    
    current = start_date
    while current <= end_date:
        for blood_type in blood_types:
            # Base demand varies by blood type (O+ and A+ most common)
            if blood_type in ['O+', 'A+']:
                base = random.randint(15, 30)
            elif blood_type in ['B+', 'O-']:
                base = random.randint(10, 20)
            else:
                base = random.randint(5, 15)
            
            # Higher demand during rainy seasons (March-May, October-December)
            month = current.month
            if month in [3, 4, 5, 10, 11, 12]:
                base = int(base * 1.5)
            
            # Weekend effect
            if current.weekday() >= 5:  # Saturday/Sunday
                base = int(base * 0.8)
            
            data.append({
                'date': current.strftime('%Y-%m-%d'),
                'blood_type': blood_type,
                'units_demanded': base,
                'units_available': random.randint(base - 5, base + 10),
                'hospital': 'Sample Hospital'
            })
        
        current += timedelta(days=1)
    
    df = pd.DataFrame(data)
    df.to_csv('forecasting/training_data.csv', index=False)
    print(f"Generated {len(df)} training records")
    return df

if __name__ == '__main__':
    generate_sample_data()