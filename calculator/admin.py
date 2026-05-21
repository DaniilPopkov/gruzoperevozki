from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import CalculationHistory


@admin.register(CalculationHistory)
class CalculationHistoryAdmin(ModelAdmin):
    list_display = ('id', 'user', 'from_city', 'to_city', 'distance', 'weight', 'service', 'final_price', 'created_at')
    list_filter = ('service', 'cargo_type', 'created_at')
    search_fields = ('user__username', 'from_city', 'to_city', 'session_key')
    readonly_fields = ('distance', 'weight', 'service', 'cargo_type', 'base_price', 'coefficient', 'final_price', 'details', 'created_at')
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False