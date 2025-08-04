from django.urls import path
from . import views

urlpatterns = [
    path('register/passenger/', views.register_passenger, name='register_passenger'),
    path('register/driver/', views.register_driver, name='register_driver'),
    path('login/', views.login_view, name='login'),
    path('verify-identity/', views.verify_identity, name='verify_identity'),
    path('verify-license/', views.verify_license, name='verify_license'),

    path('profile/', views.update_profile, name='update_profile'),

    path('logout/', views.logout_view, name='logout'),
]
