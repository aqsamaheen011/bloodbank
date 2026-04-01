from django.urls import path
from . import views

app_name = 'donors'

urlpatterns = [
    path('', views.donor_list, name='donor_list'),
    path('<int:pk>/', views.donor_detail, name='donor_detail'),
    path('create/', views.donor_create, name='donor_create'),
    path('<int:pk>/update/', views.donor_update, name='donor_update'),
    path('<int:pk>/delete/', views.donor_delete, name='donor_delete'),
    path('search/', views.search_donors, name='search_donors'),
]