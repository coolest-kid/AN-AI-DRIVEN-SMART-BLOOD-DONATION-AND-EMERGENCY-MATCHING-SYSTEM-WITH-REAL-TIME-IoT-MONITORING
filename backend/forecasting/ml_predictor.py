import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import joblib
import os

class DemandForecaster:
    def __init__(self):
        self.model = None
        self.model_path = os.path.join('forecasting', 'models', 'blood_demand_model.pkl')
    
    def prepare_features(self, df):
        """Prepare features for ML model"""
        data = pd.DataFrame(df)
        data['date'] = pd.to_datetime(data['date'])
        data['day_of_week'] = data['date'].dt.dayofweek
        data['month'] = data['date'].dt.month
        data['is_weekend'] = data['day_of_week'].isin([5, 6]).astype(int)
        
        # Tanzanian rainy seasons (March-May, October-December)
        data['is_rainy_season'] = data['month'].isin([3,4,5,10,11,12]).astype(int)
        
        return data
    
    def train(self, historical_data):
        """Train RandomForest model"""
        df = self.prepare_features(historical_data)
        
        features = ['day_of_week', 'month', 'is_weekend', 'is_rainy_season']
        X = df[features]
        y = df['units_demanded']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.model.fit(X_train, y_train)
        
        # Create models directory if it doesn't exist
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        
        # Save model
        joblib.dump(self.model, self.model_path)
        
        # Return accuracy score
        score = self.model.score(X_test, y_test)
        return score