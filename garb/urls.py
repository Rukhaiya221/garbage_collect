from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Admin
    path('admin/register/', views.admin_register, name='admin_register'),
    path('admin/login/', views.admin_login_view, name='admin_login'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/reports/<int:report_id>/assign/', views.admin_assign_driver, name='admin_assign_driver'),
    path('admin/reports/<int:report_id>/status/', views.admin_update_status, name='admin_update_status'),

    # Driver
    path('driver/register/', views.driver_register, name='driver_register'),
    path('driver/login/', views.driver_login_view, name='driver_login'),
    path('driver/dashboard/', views.driver_dashboard, name='driver_dashboard'),
    path('driver/reports/<int:report_id>/status/', views.driver_update_status, name='driver_update_status'),
    path('driver/location/', views.driver_location_update, name='driver_location_update'),

    # Citizen
    path('citizen/', views.citizen_entry, name='citizen_entry'),
    path('citizen/dashboard/', views.citizen_dashboard, name='citizen_dashboard'),
    path('citizen/report/', views.citizen_report, name='citizen_report'),
    path('citizen/logout/', views.citizen_logout, name='citizen_logout'),

    # Auth
    path('logout/', views.logout_view, name='logout'),
]
