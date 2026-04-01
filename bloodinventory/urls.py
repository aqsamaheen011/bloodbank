from django.urls import path
from . import views

app_name = 'bloodinventory'

urlpatterns = [
    path('', views.stock_list, name='stock_list'),
    path('<int:pk>/', views.stock_detail, name='stock_detail'),
    path('create/', views.stock_create, name='stock_create'),
    path('<int:pk>/update/', views.stock_update, name='stock_update'),
    path('<int:pk>/delete/', views.stock_delete, name='stock_delete'),
    path('check/', views.check_availability, name='check_availability'),
    path('issue/', views.issue_blood, name='issue_blood'),
    path('transactions/', views.transaction_list, name='transaction_list'),
    path('alerts/', views.stock_alerts, name='stock_alerts'),
]