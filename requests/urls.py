from django.urls import path
from . import views

app_name = 'requests'

urlpatterns = [
    path('', views.request_list, name='request_list'),
    path('my/', views.my_requests, name='my_requests'),
    path('<int:pk>/', views.request_detail, name='request_detail'),
    path('create/', views.request_create, name='request_create'),
    path('<int:pk>/update/', views.request_update, name='request_update'),
    path('<int:pk>/delete/', views.request_delete, name='request_delete'),
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/<int:pk>/', views.patient_detail, name='patient_detail'),
    path('patients/create/', views.patient_create, name='patient_create'),
    path('patients/<int:pk>/update/', views.patient_update, name='patient_update'),
    path('patients/<int:pk>/delete/', views.patient_delete, name='patient_delete'),
    path('<int:pk>/approve/', views.approve_request, name='approve_request'),
    path('<int:pk>/reject/', views.reject_request, name='reject_request'),
    path('emergency/', views.emergency_requests_list, name='emergency_list'),
    # Emergency Demand Management URLs
    path('emergency-management/', views.emergency_management, name='emergency_management'),
    path('crisis-response/<str:crisis_type>/', views.crisis_response, name='crisis_response'),
    path('emergency-communication/', views.emergency_communication, name='emergency_communication'),
]
