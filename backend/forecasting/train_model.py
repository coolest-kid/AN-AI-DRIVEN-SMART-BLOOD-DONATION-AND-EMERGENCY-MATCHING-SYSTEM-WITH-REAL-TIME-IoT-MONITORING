import sys
import os
import pandas as pd

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ml_predictor import DemandForecaster

def generate_sample_data():
    """Generate sample blood demand data for training"""
    from datetime import datetime, timedelta
    import random
    
    data = []
    blood_types = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']
    
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 3, 31)
    
    current = start_date
    while current <= end_date:
        for blood_type in blood_types:
            # Base demand varies by blood type
            if blood_type in ['O+', 'A+']:
                base = random.randint(15, 30)
            elif blood_type in ['B+', 'O-']:
                base = random.randint(10, 20)
            else:
                base = random.randint(5, 15)
            
            # Higher demand during rainy seasons
            month = current.month
            if month in [3, 4, 5, 10, 11, 12]:
                base = int(base * 1.5)
            
            # Weekend effect
            if current.weekday() >= 5:
                base = int(base * 0.8)
            
            data.append({
                'date': current.strftime('%Y-%m-%d'),
                'blood_type': blood_type,
                'units_demanded': base,
                'units_available': random.randint(max(0, base-5), base+10),
                'hospital': 'Sample Hospital'
            })
        
        current += timedelta(days=1)
    
    df = pd.DataFrame(data)
    df.to_csv('forecasting/training_data.csv', index=False)
    print(f"✅ Generated {len(df)} training records")
    return df

def train():
    print("=" * 50)
    print("Blood Demand Forecasting - Model Training")
    print("=" * 50)
    
    # Check if training data exists
    import os
    if not os.path.exists('forecasting/training_data.csv'):
        print("📊 Generating sample training data...")
        generate_sample_data()
    
    print("📚 Loading training data...")
    df = pd.read_csv('forecasting/training_data.csv')
    
    print(f"📈 Training on {len(df)} records...")
    forecaster = DemandForecaster()
    accuracy = forecaster.train(df.to_dict('records'))
    
    print("=" * 50)
    print(f"✅ Model training COMPLETE!")
    print(f"📊 Model Accuracy: {accuracy:.2%}")
    print(f"💾 Model saved to: forecasting/models/blood_demand_model.pkl")
    print("=" * 50)

if __name__ == '__main__':
    train()