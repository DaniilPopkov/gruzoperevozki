from .models import Category

def categories(request):
    """Добавляет все категории в контекст шаблона"""
    return {
        'categories': Category.objects.all()
    }