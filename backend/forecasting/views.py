from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from datetime import datetime, timedelta
import joblib
import os
import pandas as pd
from donor.models import BloodInventory

@require_http_methods(["GET"])
def get_forecast(request):
    """Get blood demand forecast for next 7 days"""
    
    blood_types = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']
    forecast_results = []
    
    # Load trained model if exists
    model_path = 'forecasting/models/blood_demand_model.pkl'
    model = None
    if os.path.exists(model_path):
        try:
            model = joblib.load(model_path)
            print("Model loaded successfully")
        except:
            print("Model load failed")
    
    for blood_type in blood_types:
        # Get current inventory
        try:
            inventory = BloodInventory.objects.get(blood_type=blood_type)
            current_stock = inventory.quantity_units
        except:
            current_stock = 0
        
        predictions = []
        
        for i in range(1, 8):
            future_date = datetime.now().date() + timedelta(days=i)
            
            # Make prediction
            if model is not None:
                try:
                    # Prepare features for prediction
                    features = pd.DataFrame([{
                        'day_of_week': future_date.weekday(),
                        'month': future_date.month,
                        'is_weekend': 1 if future_date.weekday() >= 5 else 0,
                        'is_rainy_season': 1 if future_date.month in [3, 4, 5, 10, 11, 12] else 0,
                    }])
                    predicted_demand = int(abs(model.predict(features)[0]))
                except:
                    predicted_demand = 10
            else:
                # Fallback prediction (when no model trained)
                if blood_type in ['O+', 'A+']:
                    predicted_demand = 15
                elif blood_type in ['B+', 'O-']:
                    predicted_demand = 10
                else:
                    predicted_demand = 5
                
                # Weekend adjustment
                if future_date.weekday() >= 5:
                    predicted_demand = int(predicted_demand * 0.8)
            
            predictions.append({
                'date': future_date.strftime('%Y-%m-%d'),
                'day': future_date.strftime('%A'),
                'predicted_demand': predicted_demand,
                'current_stock': current_stock,
                'will_shortage': predicted_demand > current_stock,
                'shortage_units': max(0, predicted_demand - current_stock)
            })
        
        # Calculate summary for this blood type
        total_predicted = sum(p['predicted_demand'] for p in predictions)
        days_with_shortage = sum(1 for p in predictions if p['will_shortage'])
        
        forecast_results.append({
            'blood_type': blood_type,
            'current_stock': current_stock,
            'total_predicted_7days': total_predicted,
            'days_with_shortage': days_with_shortage,
            'predictions': predictions
        })
    
    return JsonResponse({
        'status': 'success',
        'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'forecast_period': 'Next 7 days',
        'model_loaded': model is not None,
        'forecast': forecast_results
    })

def forecast_dashboard(request):
    return render(request, 'forecasting/dashboard.html')

