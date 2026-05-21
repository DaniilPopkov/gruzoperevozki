from django.db import models
from django.contrib.auth.models import User
from vehicles.models import CargoType
from services.models import Service


class CalculationHistory(models.Model):
    """История расчетов пользователей"""
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        verbose_name='Пользователь',
        null=True, 
        blank=True, 
        related_name='calculations'
    )
    session_key = models.CharField('Ключ сессии', max_length=40, db_index=True, blank=True)
    
    from_city = models.CharField('Откуда', max_length=100, blank=True, default='')
    to_city = models.CharField('Куда', max_length=100, blank=True, default='')
    distance = models.IntegerField('Расстояние (км)', default=0)
    weight = models.DecimalField('Вес (кг)', max_digits=10, decimal_places=2, default=0)
    
    # Связь с услугой
    service = models.ForeignKey(
        Service, 
        on_delete=models.SET_NULL, 
        verbose_name='Услуга',
        null=True, 
        related_name='calculations'
    )
    
    cargo_type = models.ForeignKey(
        CargoType, 
        on_delete=models.SET_NULL, 
        verbose_name='Тип груза',
        null=True, 
        related_name='calculations'
    )
    
    base_price = models.DecimalField('Базовая цена', max_digits=10, decimal_places=2, default=0)
    coefficient = models.DecimalField('Коэффициент', max_digits=3, decimal_places=2, default=1.0)
    final_price = models.DecimalField('Итоговая цена', max_digits=10, decimal_places=2, default=0)
    
    details = models.JSONField('Детали расчета', default=dict, blank=True)
    created_at = models.DateTimeField('Дата расчета', auto_now_add=True)
    
    class Meta:
        verbose_name = 'История расчета'
        verbose_name_plural = 'История расчетов'
        ordering = ['-created_at']
    
    def __str__(self):
        service_name = self.service.title if self.service else 'Неизвестная услуга'
        return f"{service_name}: {self.distance}км, {self.weight}кг - {self.final_price}₽"