from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import VehicleType, CargoType


@admin.register(VehicleType)
class VehicleTypeAdmin(ModelAdmin):
    list_display = ['name', 'capacity_kg', 'body_type', 'price_per_km', 'is_active', 'is_popular', 'order']
    list_filter = ['body_type', 'is_active', 'suitable_cargo_types']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['price_per_km', 'is_active', 'is_popular', 'order']
    filter_horizontal = ['suitable_cargo_types']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'slug', 'description', 'image')
        }),
        ('Характеристики', {
            'fields': ('capacity_kg', 'body_type', 'volume_m3')
        }),
        ('Цены', {
            'fields': ('price_per_km', 'price_per_kg', 'min_price')
        }),
        ('Связи', {
            'fields': ('suitable_cargo_types',)
        }),
        ('Статус', {
            'fields': ('is_active', 'is_popular', 'order')
        }),
        ('Особенности', {
            'fields': ('features',),
            'classes': ('collapse',)
        }),
    )


@admin.register(CargoType)
class CargoTypeAdmin(ModelAdmin):
    list_display = ['name', 'cargo_class', 'coefficient', 'requires_refrigerator', 'is_active', 'order']
    list_filter = ['cargo_class', 'requires_refrigerator', 'requires_isothermal', 'is_active']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['coefficient', 'is_active', 'order']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'slug', 'cargo_class', 'coefficient', 'description', 'is_active', 'order')
        }),
        ('Температурный режим', {
            'fields': ('temperature_min', 'temperature_max'),
            'classes': ('collapse',)
        }),
        ('Требования к транспорту', {
            'fields': ('requires_refrigerator', 'requires_isothermal', 'requires_tent'),
            'classes': ('collapse',)
        }),
    )