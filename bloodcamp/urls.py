from django.urls import path
from . import views

app_name = 'bloodcamp'

urlpatterns = [
    path('', views.camp_list, name='camp_list'),
    path('<int:pk>/', views.camp_detail, name='camp_detail'),
    path('create/', views.camp_create, name='camp_create'),
    path('<int:pk>/update/', views.camp_update, name='camp_update'),
    path('<int:pk>/delete/', views.camp_delete, name='camp_delete'),
]

