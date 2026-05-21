from django.core.mail.backends.console import EmailBackend
import sys

class DebugEmailBackend(EmailBackend):
    """
    Улучшенный бэкенд для отладки писем.
    Выводит письма в консоль в читаемом виде.
    """
    
    def write_message(self, message):
        # Очищаем вывод от base64 кодирования
        msg = message.message()
        
        # Получаем тему письма
        subject = msg.get('Subject', 'Без темы')
        
        # Получаем получателей
        to = msg.get('To', '')
        
        # Получаем отправителя
        from_email = msg.get('From', '')
        
        # Разбираем multipart сообщение
        if msg.is_multipart():
            text_content = None
            html_content = None
            
            for part in msg.walk():
                if part.get_content_type() == 'text/plain':
                    # Декодируем текстовую часть
                    payload = part.get_payload(decode=True)
                    text_content = payload.decode('utf-8', errors='replace')
                elif part.get_content_type() == 'text/html':
                    # Декодируем HTML часть
                    payload = part.get_payload(decode=True)
                    html_content = payload.decode('utf-8', errors='replace')
            
            # Выводим в консоль 
            print('\n' + '='*80, file=sys.stderr)
            print('ПИСЬМО: {}'.format(subject), file=sys.stderr)
            print('Кому: {}'.format(to), file=sys.stderr)
            print('От: {}'.format(from_email), file=sys.stderr)
            print('='*80, file=sys.stderr)
            
            if text_content:
                print('\nТЕКСТОВАЯ ВЕРСИЯ:', file=sys.stderr)
                print('-'*40, file=sys.stderr)
                print(text_content, file=sys.stderr)
            
            if html_content:
                print('\nHTML ВЕРСИЯ (первые 500 символов):', file=sys.stderr)
                print('-'*40, file=sys.stderr)
                # Показываем только начало HTML для читаемости
                print(html_content[:500] + '...', file=sys.stderr)
            
            print('\n' + '='*80 + '\n', file=sys.stderr)
        else:
            # Простое сообщение
            payload = msg.get_payload(decode=True)
            content = payload.decode('utf-8', errors='replace')
            
            print('\n' + '='*80, file=sys.stderr)
            print('ПИСЬМО: {}'.format(subject), file=sys.stderr)
            print('Кому: {}'.format(to), file=sys.stderr)
            print('От: {}'.format(from_email), file=sys.stderr)
            print('='*80, file=sys.stderr)
            print(content, file=sys.stderr)
            print('='*80 + '\n', file=sys.stderr)