#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def load_initial_data():
    """Загружает фикстуры после миграции в правильном порядке"""
    from django.core.management import call_command
    from pathlib import Path
    
    print("\n" + "=" * 60)
    print("📂 ЗАГРУЗКА ТЕСТОВЫХ ДАННЫХ")
    print("=" * 60)
    
    # Фикстуры в правильном порядке (сначала зависимые)
    fixtures = [
        # 1. Типы грузов (CargoType) - ни от кого не зависят
        ('vehicles/fixtures/cargo_types.json', 'Типы грузов', 'vehicles'),
        
        # 2. Транспорт (VehicleType) - зависит от CargoType (suitable_cargo_types)
        ('vehicles/fixtures/vehicles.json', 'Автопарк', 'vehicles'),
        
        # 3. Услуги (Service) - ни от кого не зависят
        ('services/fixtures/services.json', 'Услуги', 'services'),
        
        # 4. Категории блога (Category) - ни от кого не зависят
        ('blog/fixtures/categories.json', 'Категории блога', 'blog'),
        
        # 5. Посты блога (Post) - зависят от Category
        ('blog/fixtures/posts.json', 'Посты блога', 'blog'),
        
        # 6. Отзывы (Review) - зависят от Service
        ('reviews/fixtures/reviews.json', 'Отзывы', 'reviews'),
    ]
    
    loaded_count = 0
    failed_count = 0
    
    for fixture_path, fixture_name, app_name in fixtures:
        # Проверяем, существует ли файл
        if not Path(fixture_path).exists():
            print(f"   ⚠️ Файл не найден: {fixture_path}")
            failed_count += 1
            continue
            
        try:
            call_command('loaddata', fixture_path, verbosity=0)
            print(f"   ✅ {fixture_name} - загружены")
            loaded_count += 1
        except Exception as e:
            print(f"   ❌ {fixture_name} - ошибка: {str(e)[:50]}...")
            failed_count += 1
    
    print("=" * 60)
    print(f"📊 Результат: загружено {loaded_count}, ошибок {failed_count}")
    print("✅ Загрузка завершена!")
    print("=" * 60 + "\n")


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cargo_transport.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    
    # Получаем команду, которую ввёл пользователь
    command = sys.argv[1] if len(sys.argv) > 1 else ''
    
    # Выполняем команду
    execute_from_command_line(sys.argv)
    
    # Если команда была 'migrate' - загружаем фикстуры
    if command == 'migrate':
        load_initial_data()


if __name__ == '__main__':
    main()