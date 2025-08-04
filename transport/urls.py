from django.urls import path
from . import views

urlpatterns = [
    path('updates/', views.travel_update_list, name='travel_update_list'),
    path('updates/<int:pk>/', views.travel_update_detail, name='travel_update_detail'),

    #PaASSENGER VIEWS
    path('purchase-pass/', views.purchase_pass, name='purchase_pass'),
    path('my-passes/', views.my_passes, name='my_passes'),
    path('report-agbero/', views.report_agbero, name='report_agbero'),
    path('routes/', views.routes_list, name='routes_list'),
    path('agbero-map/', views.agbero_map_view, name='agbero_map_view'),

    # API ENDPOINTS
    path('agbero-map-data/', views.agbero_report_map_data, name='agbero_report_map_data'), 

    # DRIVER VIEWS
    path('driver/validate-pass/', views.validate_pass, name='validate_pass'),
    path('driver/assigned-route/', views.assigned_route_view, name='assigned_route'),
    path('driver/agbero-map/', views.agbero_map_view_driver, name='agbero_map_driver'),
    path('driver/report-agbero/', views.driver_report_agbero, name='driver_report_agbero'),



    #ADMIN VIEWS
    path('admin/passes/', views.all_passes_view, name='all_passes'),
    path('admin/routes/', views.routes_manage_view, name='routes_manage'),
    path('admin/routes/update/<int:route_id>/', views.update_route, name='update_route'),
    path('admin/routes/delete/<int:route_id>/', views.delete_route, name='delete_route'),
    path('admin/buses/', views.buses_manage_view, name='buses_manage'),
    path('admin/assign-driver/', views.assign_driver, name='assign_driver'),
    path('admin/agbero-reports/', views.agbero_reports_admin, name='agbero_reports_admin'),
    path('admin/driver-verifications/', views.driver_verifications_view, name='driver_verifications'),
    path('admin/buses/<int:bus_id>/edit/', views.edit_bus, name='edit_bus'),
    path('admin/buses/<int:bus_id>/delete/', views.delete_bus, name='delete_bus'),
    path('admin/reports/<int:report_id>/map/', views.report_detail_map, name='report_detail_map'),
    path('admin/create-update/', views.create_travel_update, name='create_travel_update'),
    path('admin/update/<int:pk>/edit/', views.edit_travel_update, name='edit_travel_update'),
    path('admin/update/<int:pk>/delete/', views.delete_travel_update, name='delete_travel_update'),
    # path('admin/agbero-reports/delete/<int:report_id>/', views.delete_agbero_report, name='delete_agbero_report'),
    # path('admin/agbero-reports/resolve/<int:report_id>/', views.resolve_agbero_report, name='resolve_agbero_report'),
    # path('admin/agbero-reports/resolve-all/', views.resolve_all_agbero_reports, name='resolve_all_agbero_reports'),
    
]
