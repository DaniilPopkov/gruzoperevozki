from django.db import models
from django.urls import reverse
from django.utils.text import slugify

class Category(models.Model):
    """Категория для постов (блог или новости)"""
    name = models.CharField('Название', max_length=100)
    slug = models.SlugField('URL', unique=True)
    
    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
    
    def __str__(self):
        return self.name


class Post(models.Model):
    """Модель поста (блог или новость)"""
    title = models.CharField('Заголовок', max_length=200)
    slug = models.SlugField('URL', unique=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, verbose_name='Категория', related_name='posts')
    excerpt = models.TextField('Краткое содержание', help_text='Отображается в списке')
    content = models.TextField('Полное содержание')
    image = models.ImageField('Изображение', upload_to='blog/', blank=True, null=True)
    views = models.PositiveIntegerField('Просмотры', default=0)
    is_published = models.BooleanField('Опубликовано', default=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Пост'
        verbose_name_plural = 'Посты'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('post_detail', args=[self.slug])