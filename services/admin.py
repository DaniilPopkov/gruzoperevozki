from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Service


@admin.register(Service)
class ServiceAdmin(ModelAdmin):
    list_display = ('id', 'title', 'price_per_km', 'min_price', 'is_active', 'is_popular', 'order')
    list_editable = ('price_per_km', 'min_price', 'is_active', 'is_popular', 'order')
    list_filter = ('is_active', 'is_popular')
    search_fields = ('title',)
    prepopulated_fields = {'slug': ('title',)}
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'slug', 'description', 'full_description', 'icon', 'image')
        }),
        ('Цены', {
            'fields': ('price_display', 'price_per_km', 'price_per_kg', 'min_price')
        }),
        ('Связи с грузами и транспортом', {
            'fields': ('cargo_types', 'recommended_vehicles')
        }),
        ('Настройки отображения', {
            'fields': ('order', 'is_active', 'is_popular', 'views')
        }),
    )