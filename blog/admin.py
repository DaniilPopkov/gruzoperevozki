from django.contrib import admin
from unfold.admin import ModelAdmin  
from .models import Category, Post

@admin.register(Category)
class CategoryAdmin(ModelAdmin):  
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Post)
class PostAdmin(ModelAdmin):  
    list_display = ('title', 'category', 'views', 'is_published', 'created_at')
    list_filter = ('category', 'is_published', 'created_at')
    search_fields = ('title', 'excerpt', 'content')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('views',)
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'slug', 'category', 'image', 'is_published')
        }),
        ('Содержание', {
            'fields': ('excerpt', 'content')
        }),
        ('Статистика', {
            'fields': ('views',)
        }),
    )