from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class CargoType(models.Model):
    """Тип груза с требованиями к транспорту и коэффициентом"""

    CARGO_CLASSES = [
        ('perishable', 'Скоропортящийся'),
        ('frozen', 'Замороженный'),
        ('dry', 'Сухой'),
        ('drinks', 'Напитки'),
    ]

    name = models.CharField('Название', max_length=100)
    slug = models.SlugField('URL', unique=True, blank=True)
    cargo_class = models.CharField('Класс груза', max_length=20, choices=CARGO_CLASSES, default='dry')
    coefficient = models.DecimalField('Коэффициент стоимости', max_digits=4, decimal_places=2, default=1.0)
    description = models.TextField('Описание', blank=True)
    temperature_min = models.IntegerField('Мин. температура (°C)', null=True, blank=True)
    temperature_max = models.IntegerField('Макс. температура (°C)', null=True, blank=True)

    # Требования к транспорту
    requires_refrigerator = models.BooleanField('Требует рефрижератор', default=False)
    requires_isothermal = models.BooleanField('Требует изотермический', default=False)
    requires_tent = models.BooleanField('Требует тент', default=False)

    is_active = models.BooleanField('Активен', default=True)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Тип груза'
        verbose_name_plural = 'Типы грузов'
        ordering = ['order']

    def __str__(self):
        temp = ""
        if self.temperature_min is not None and self.temperature_max is not None:
            temp = f" ({self.temperature_min}°C…{self.temperature_max}°C)"
        return f"{self.name}{temp} (x{self.coefficient})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class VehicleType(models.Model):
    """Модель транспорта"""

    BODY_TYPES = [
        ('refrigerator', 'Рефрижератор'),
        ('isothermal', 'Изотермический'),
        ('tent', 'Тентованный'),
        ('flatbed', 'Бортовой/Каркасный'),
        ('van', 'Цельнометаллический'),
    ]

    name = models.CharField('Название', max_length=200)
    slug = models.SlugField('URL', unique=True, blank=True)

    # Характеристики
    capacity_kg = models.PositiveIntegerField('Грузоподъемность (кг)')
    body_type = models.CharField('Тип кузова', max_length=20, choices=BODY_TYPES)
    volume_m3 = models.DecimalField('Объем (м³)', max_digits=8, decimal_places=1, null=True, blank=True)

    # Цены
    price_per_km = models.DecimalField('Цена за км (₽)', max_digits=10, decimal_places=2)
    price_per_kg = models.DecimalField('Цена за кг (₽)', max_digits=10, decimal_places=2, default=0)
    min_price = models.DecimalField('Минимальная стоимость (₽)', max_digits=10, decimal_places=2, default=0)

    # Связь с типами грузов
    suitable_cargo_types = models.ManyToManyField(
        CargoType,
        verbose_name='Подходит для грузов',
        blank=True,
        related_name='suitable_vehicles'
    )

    # Изображение
    image = models.ImageField('Изображение', upload_to='vehicles/', blank=True, null=True)

    # Статус
    is_active = models.BooleanField('Активен', default=True)
    is_popular = models.BooleanField('Популярный', default=False)
    order = models.PositiveIntegerField('Порядок отображения', default=0)

    description = models.TextField('Описание', blank=True)
    features = models.TextField('Особенности', blank=True)

    class Meta:
        verbose_name = 'Транспорт'
        verbose_name_plural = 'Транспорт'
        ordering = ['order', 'capacity_kg']

    def __str__(self):
        return f"{self.name} ({self.capacity_kg} кг)"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('vehicles:vehicle_detail', args=[self.slug])