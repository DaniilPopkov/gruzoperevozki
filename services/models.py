from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from vehicles.models import CargoType, VehicleType


class Service(models.Model):
    title = models.CharField('Название услуги', max_length=200)
    slug = models.SlugField('URL', unique=True, blank=True)
    description = models.TextField('Краткое описание')
    full_description = models.TextField('Полное описание', blank=True)

    icon = models.CharField('Иконка', max_length=50, blank=True, default='bi-truck')
    image = models.ImageField('Изображение', upload_to='services/', blank=True, null=True)

    
    price_display = models.CharField('Цена (для отображения)', max_length=100, blank=True)
    price_per_km = models.DecimalField(
        'Цена за км (₽)', 
        max_digits=10, 
        decimal_places=2, 
        default=0,
        help_text='Базовая цена за километр'
    )
    price_per_kg = models.DecimalField(
        'Цена за кг (₽)', 
        max_digits=10, 
        decimal_places=2, 
        default=0,
        help_text='Базовая цена за килограмм (если применимо)'
    )
    min_price = models.DecimalField(
        'Минимальная стоимость (₽)', 
        max_digits=10, 
        decimal_places=2, 
        default=0,
        help_text='Минимальная стоимость заказа'
    )


    cargo_types = models.ManyToManyField(CargoType, blank=True)
    recommended_vehicles = models.ManyToManyField(VehicleType, blank=True)

    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    is_popular = models.BooleanField(default=False)

    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'title']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('services:service_detail', args=[self.slug])