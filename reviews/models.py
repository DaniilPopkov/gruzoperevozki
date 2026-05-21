from django.db import models
from django.contrib.auth.models import User
from services.models import Service
from django.core.validators import MinValueValidator, MaxValueValidator

class Review(models.Model):
    """Модель отзыва"""
    
    STATUS_CHOICES = [
        ('pending', 'На модерации'),
        ('approved', 'Одобрен'),
        ('rejected', 'Отклонен'),
    ]
    
    # Информация об авторе
    user = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        verbose_name='Пользователь',
        null=True, 
        blank=True,
        related_name='reviews'
    )
    author_name = models.CharField('Имя автора', max_length=100)
    author_email = models.EmailField('Email автора', blank=True)
    
    # Связь с услугой (необязательно)
    service = models.ForeignKey(
        Service,
        on_delete=models.SET_NULL,
        verbose_name='Услуга',
        null=True,
        blank=True,
        related_name='reviews'
    )
    
    # Содержание отзыва
    rating = models.PositiveSmallIntegerField(
        'Оценка',
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text='Оценка от 1 до 5'
    )
    title = models.CharField('Заголовок', max_length=200, blank=True)
    content = models.TextField('Текст отзыва')
    
    # Преимущества и недостатки
    pros = models.TextField('Достоинства', blank=True)
    cons = models.TextField('Недостатки', blank=True)
    
    # Модерация
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='pending')
    moderator_comment = models.TextField('Комментарий модератора', blank=True)
    
    # Ответ компании
    response = models.TextField('Ответ компании', blank=True)
    response_date = models.DateTimeField('Дата ответа', null=True, blank=True)
    
    # Вспомогательные поля
    is_verified = models.BooleanField('Подтвержденный заказ', default=False)
    helpful_count = models.PositiveIntegerField('Помогло', default=0)
    
    # Даты
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    published_at = models.DateTimeField('Дата публикации', null=True, blank=True)
    
    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['service', 'status']),
        ]
    
    def __str__(self):
        return f"Отзыв от {self.author_name} - {self.rating}★"
    
    def get_rating_stars(self):
        """Возвращает звезды для отображения"""
        return '★' * self.rating + '☆' * (5 - self.rating)
    
    def approve(self):
        """Одобрить отзыв"""
        from django.utils import timezone
        self.status = 'approved'
        self.published_at = timezone.now()
        self.save()
    
    def reject(self, comment=''):
        """Отклонить отзыв"""
        self.status = 'rejected'
        self.moderator_comment = comment
        self.save()


class ReviewVote(models.Model):
    """Голоса за полезность отзыва"""
    VOTE_CHOICES = [
        ('helpful', 'Помогло'),
        ('not_helpful', 'Не помогло'),
    ]
    
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='votes'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    session_key = models.CharField('Ключ сессии', max_length=40, blank=True)
    vote = models.CharField('Голос', max_length=20, choices=VOTE_CHOICES)
    created_at = models.DateTimeField('Дата', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Голос'
        verbose_name_plural = 'Голоса'
        unique_together = [['review', 'user'], ['review', 'session_key']]
    
    def __str__(self):
        return f"Голос за отзыв {self.review.id}"