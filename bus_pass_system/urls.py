from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('t/', include('transport.urls')),
    path('auth/', include('accounts.urls')),
    path('dashboard/passenger/', views.passenger_dashboard, name='passenger_dashboard'),
    path('dashboard/driver/', views.driver_dashboard, name='driver_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),    
    path('', views.home_view, name='home'), 
    path('agbero-map-data/', views.agbero_map_data, name='agbero_map_data'),
    path('notifications/', views.notification_list_view, name='notification_list'),
    path('notifications/unread-count/', views.notification_unread_count, name='notification_unread_count'),



]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
