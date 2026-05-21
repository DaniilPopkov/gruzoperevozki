from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings

def send_new_order_notification(order):
    """Отправка уведомления менеджеру о новой заявке"""
    subject = f'Новая заявка #{order.id} от {order.name}'
    
    # Определяем тип груза
    if order.cargo_type_choice:
        cargo_type_display = f"{order.cargo_type_choice.name} (коэф. x{order.cargo_type_choice.coefficient})"
    else:
        cargo_type_display = order.cargo_type or 'не указан'
    
    # Формируем текст письма
    message = f"""
    Поступила новая заявка на перевозку:
    
    Имя: {order.name}
    Телефон: {order.phone}
    Email: {order.email or 'не указан'}
    
    Услуга: {order.get_service_display()}
    Маршрут: {order.from_city} → {order.to_city}
    Вес груза: {order.cargo_weight or 'не указан'}
    Тип груза: {cargo_type_display}
    
    Сообщение: {order.message or 'нет'}
    
    Дата заявки: {order.created_at.strftime('%d.%m.%Y %H:%M')}
    
    Ссылка на админку: http://127.0.0.1:8000/admin/pages/contactrequest/{order.id}/change/
    """
    
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [settings.ADMIN_EMAIL],
        fail_silently=False,
    )

def send_order_confirmation_to_client(order):
    """Отправка подтверждения клиенту"""
    if not order.email:
        return
    
    subject = f'Заявка #{order.id} принята - HaulHub'
    
    # Определяем тип груза
    if order.cargo_type_choice:
        cargo_type_display = f"{order.cargo_type_choice.name} (коэф. x{order.cargo_type_choice.coefficient})"
    else:
        cargo_type_display = order.cargo_type or 'не указан'
    
    # Используем HTML шаблон для красивого письма
    html_message = render_to_string('emails/order_confirmation.html', {
        'order': order,
        'cargo_type_display': cargo_type_display
    })
    
    send_mail(
        subject,
        'Спасибо за заявку! Мы свяжемся с вами в ближайшее время.',
        settings.DEFAULT_FROM_EMAIL,
        [order.email],
        html_message=html_message,
        fail_silently=False,
    )

def send_cancellation_request_notification(order):
    """Отправка уведомления админу о запросе отмены"""
    from django.core.mail import send_mail
    from django.conf import settings
    
    subject = f' ЗАПРОС ОТМЕНЫ заказа #{order.id}'
    
    message = f"""
    Клиент запросил отмену заказа #{order.id}
    
    Клиент: {order.name}
    Телефон: {order.phone}
    Email: {order.email or 'не указан'}
    
    Маршрут: {order.from_city} → {order.to_city}
    Вес: {order.cargo_weight} кг
    Услуга: {order.get_service_display()}
    
    ПРИЧИНА ОТМЕНЫ:
    {order.cancellation_reason}
    
    Для подтверждения отмены перейдите в админку:
    http://127.0.0.1:8000/admin/pages/contactrequest/{order.id}/change/
    """
    
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [settings.ADMIN_EMAIL],
        fail_silently=False,
    )