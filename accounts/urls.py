from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('users/', views.user_list, name='user_list'),
    path('users/<int:pk>/delete/', views.user_delete, name='user_delete'),
    path('logout/', views.custom_logout, name='logout'),  # <-- СВОЙ ВЫХОД
]