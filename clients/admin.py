from django.contrib import admin
from .models import Client, Request, Comment

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'responsible', 'created_at')
    list_filter = ('source', 'responsible')
    search_fields = ('full_name', 'phone', 'email')

@admin.register(Request)
class RequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'status', 'amount', 'employee', 'created_at')
    list_filter = ('status', 'employee')
    search_fields = ('title', 'client__full_name')
    date_hierarchy = 'created_at'