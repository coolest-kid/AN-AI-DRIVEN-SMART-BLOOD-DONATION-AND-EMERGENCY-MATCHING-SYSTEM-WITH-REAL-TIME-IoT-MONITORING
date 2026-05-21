# forecasting/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.forecast_dashboard, name='forecast_dashboard'),
     path('api/forecast/', views.get_forecast, name='forecast'),
]
