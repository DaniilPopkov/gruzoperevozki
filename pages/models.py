from django.db import models
from services.models import Service
from calculator.models import CargoType
from vehicles.models import VehicleType


class ContactRequest(models.Model):
    """Заявка с контактной формы"""
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('in_progress', 'В обработке'),
        ('completed', 'Выполнена'),
        ('cancelled', 'Отменена'),
        ('pending_cancel', 'Запрошена отмена'),
    ]
    
    # Контактная информация
    name = models.CharField('Имя', max_length=100)
    phone = models.CharField('Телефон', max_length=20)
    email = models.EmailField('Email', blank=True)
    
    # Информация о перевозке
    from_city = models.CharField('Откуда', max_length=100)
    to_city = models.CharField('Куда', max_length=100)
    distance = models.IntegerField('Расстояние (км)', null=True, blank=True)
    cargo_weight = models.DecimalField('Вес груза (кг)', max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Связи
    service = models.ForeignKey(
        Service, 
        on_delete=models.SET_NULL, 
        verbose_name='Услуга', 
        null=True, 
        blank=True,
        related_name='orders'
    )
    cargo_type = models.ForeignKey(
        CargoType,
        on_delete=models.SET_NULL,
        verbose_name='Тип груза',
        null=True,
        blank=True,
        related_name='orders'
    )
    vehicle = models.ForeignKey(
        VehicleType,
        on_delete=models.SET_NULL,
        verbose_name='Рекомендуемый транспорт',
        null=True,
        blank=True,
        related_name='orders'
    )
    
    # Дополнительно
    message = models.TextField('Сообщение', blank=True)
    
    # Статус
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    processed_at = models.DateTimeField('Дата обработки', null=True, blank=True)

    cancellation_requested_at = models.DateTimeField('Запрошена отмена', null=True, blank=True)
    cancellation_reason = models.TextField('Причина отмены', blank=True)
    
    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"#{self.id} - {self.name} ({self.phone})"
    
    def get_service_display(self):
        return self.service.title if self.service else 'Не выбрана'
    
    def get_recommended_vehicle(self):
        """Автоматический подбор транспорта по весу груза"""
        if not self.cargo_weight:
            return None
        
        weight = float(self.cargo_weight)
        return VehicleType.objects.filter(capacity_kg__gte=weight, is_active=True).order_by('capacity_kg').first()
    
    def save(self, *args, **kwargs):
        if not self.vehicle and self.cargo_weight:
            recommended = self.get_recommended_vehicle()
            if recommended:
                self.vehicle = recommended
        super().save(*args, **kwargs)