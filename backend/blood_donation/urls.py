from django.contrib import admin
from donor import views as donor_views
from django.urls import path, include

urlpatterns = [
    
    path('', donor_views.landing_page, name='landing'),
    path('admin/', admin.site.urls),
    path('admin/home/', donor_views.landing_page, name='admin_home'),
    path('donor/', include('donor.urls')),
    path('forecast/', include('forecasting.urls')),
]



