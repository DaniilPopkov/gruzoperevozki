from django.contrib import admin
from unfold.admin import ModelAdmin, StackedInline  # <-- Импортируем из unfold
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Profile

class ProfileInline(StackedInline):  # <-- Меняем наследование
    """Встраиваемый профиль для админки пользователя"""
    model = Profile
    can_delete = False
    verbose_name_plural = 'Профиль'

class UserAdmin(BaseUserAdmin, ModelAdmin):  # <-- Добавляем ModelAdmin
    """Расширенный UserAdmin с профилем"""
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_phone')
    
    def get_phone(self, obj):
        return obj.profile.phone
    get_phone.short_description = 'Телефон'

# Перерегистрируем модель User
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

@admin.register(Profile)
class ProfileAdmin(ModelAdmin):  # <-- Меняем наследование
    list_display = ('user', 'phone', 'company_name', 'is_verified', 'created_at')
    list_filter = ('is_verified', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone', 'company_name')
    list_editable = ('is_verified',)