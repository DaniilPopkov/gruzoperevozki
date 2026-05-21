from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import ContactRequest


@admin.register(ContactRequest)
class ContactRequestAdmin(ModelAdmin):
    list_display = ('id', 'name', 'phone', 'from_city', 'to_city', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    list_editable = ('status',)
    search_fields = ('name', 'phone', 'email', 'from_city', 'to_city')
    readonly_fields = ('cancellation_requested_at', 'cancellation_reason', 'created_at')
    
    fieldsets = (
        ('Контактная информация', {
            'fields': ('name', 'phone', 'email')
        }),
        ('Маршрут и груз', {
            'fields': ('from_city', 'to_city', 'cargo_weight', 'service', 'cargo_type', 'vehicle')
        }),
        ('Сообщение', {
            'fields': ('message',)
        }),
        ('Статус', {
            'fields': ('status', 'cancellation_requested_at', 'cancellation_reason')
        }),
    )
    
    actions = ['approve_cancellation', 'reject_cancellation']
    
    def approve_cancellation(self, request, queryset):
        count = 0
        for order in queryset.filter(status='pending_cancel'):
            order.status = 'cancelled'
            order.save()
            count += 1
        self.message_user(request, f'Одобрена отмена {count} заказов')
    approve_cancellation.short_description = 'Одобрить отмену выбранных заказов'
    
    def reject_cancellation(self, request, queryset):
        count = 0
        for order in queryset.filter(status='pending_cancel'):
            order.status = 'in_progress'
            order.cancellation_reason = ''
            order.cancellation_requested_at = None
            order.save()
            count += 1
        self.message_user(request, f'Отклонена отмена {count} заказов')
    reject_cancellation.short_description = 'Отклонить отмену выбранных заказов'