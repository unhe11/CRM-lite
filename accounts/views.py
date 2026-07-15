from django.shortcuts import render
from django.contrib.auth import logout
from django.contrib import messages

def custom_logout(request):
    logout(request)
    messages.success(request, '👋 Вы вышли из системы')
    return render(request, 'registration/logged_out.html')  # Явно указываем путь