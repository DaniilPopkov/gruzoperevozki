from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Review


@admin.register(Review)
class ReviewAdmin(ModelAdmin):
    list_display = ['id', 'author_name', 'rating', 'title', 'service', 'status', 'created_at']
    list_filter = ['status', 'rating', 'created_at']
    search_fields = ['author_name', 'author_email', 'title', 'content', 'service__title']
    list_editable = ['status']
    list_display_links = ['id', 'title']
    
    # Добавляем поля для просмотра в детальной странице
    fieldsets = (
        ('Информация об авторе', {
            'fields': ('author_name', 'author_email', 'user')
        }),
        ('Отзыв', {
            'fields': ('service', 'rating', 'title', 'content'),
            'description': 'Текст отзыва клиента'
        }),
        ('Достоинства и недостатки', {
            'fields': ('pros', 'cons'),
            'classes': ('collapse',)
        }),
        ('Модерация', {
            'fields': ('status', 'moderator_comment', 'response', 'response_date'),
            'description': 'Управление отзывом и ответ компании'
        }),
        ('Статистика', {
            'fields': ('helpful_count', 'is_verified', 'published_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at', 'helpful_count']
    
    # Добавляем действия
    actions = ['approve_reviews', 'reject_reviews']
    
    def approve_reviews(self, request, queryset):
        queryset.update(status='approved', published_at=timezone.now())
        self.message_user(request, f'Одобрено {queryset.count()} отзывов')
    approve_reviews.short_description = 'Одобрить выбранные отзывы'
    
    def reject_reviews(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, f'Отклонено {queryset.count()} отзывов')
    reject_reviews.short_description = 'Отклонить выбранные отзывы'