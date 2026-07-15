from django.urls import path
from . import views

app_name = 'clients'

urlpatterns = [
    path('', views.request_list, name='request_list'),
    path('request/<int:pk>/', views.request_detail, name='request_detail'),
    path('request/create/', views.request_create, name='request_create'),
    path('request/<int:pk>/change-status/', views.change_status, name='change_status'),
    path('request/<int:pk>/edit/', views.request_edit, name='request_edit'),
    path('request/<int:pk>/delete/', views.request_delete, name='request_delete'),
    path('logout/', views.custom_logout, name='logout'),  # <-- ДОБАВЬТЕ ЭТО
]