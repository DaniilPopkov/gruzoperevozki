// Основные скрипты для HaulHub

// Анимация счетчиков при прокрутке (с защитой от конфликтов)
function animateNumbers() {
    const numbers = document.querySelectorAll('.stat-number');
    
    numbers.forEach(number => {
        // Сохраняем оригинальное значение
        const originalText = number.innerText;
        const target = parseInt(originalText);
        
        // Добавляем класс для CSS анимации
        number.classList.add('animate-number');
        
        // Плавное увеличение
        let current = 0;
        const increment = target / 50;
        const duration = 1500; // 1.5 секунды
        const startTime = performance.now();
        
        const updateNumber = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            current = Math.floor(progress * target);
            number.innerText = current + '+';
            
            if (progress < 1) {
                requestAnimationFrame(updateNumber);
            } else {
                number.innerText = target + '+';
            }
        };
        
        // Запускаем анимацию только когда элемент виден
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    requestAnimationFrame(updateNumber);
                    observer.unobserve(entry);
                }
            });
        }, { threshold: 0.5 });
        
        observer.observe(number);
    });
}

// Маска для телефона (оптимизированная)
function phoneMask(phoneInput) {
    phoneInput.addEventListener('input', function(e) {
        let value = e.target.value.replace(/\D/g, '');
        
        // Убираем первую цифру если это 7 или 8
        if (value.startsWith('7') || value.startsWith('8')) {
            value = value.substring(1);
        }
        
        // Ограничиваем длину
        if (value.length > 10) {
            value = value.substring(0, 10);
        }
        
        // Применяем маску
        if (value.length === 0) {
            e.target.value = '';
        } else if (value.length <= 3) {
            e.target.value = `+7 (${value}`;
        } else if (value.length <= 6) {
            e.target.value = `+7 (${value.substring(0, 3)}) ${value.substring(3)}`;
        } else if (value.length <= 8) {
            e.target.value = `+7 (${value.substring(0, 3)}) ${value.substring(3, 6)}-${value.substring(6)}`;
        } else {
            e.target.value = `+7 (${value.substring(0, 3)}) ${value.substring(3, 6)}-${value.substring(6, 8)}-${value.substring(8, 10)}`;
        }
    });
    
    // Запрещаем ввод не цифр
    phoneInput.addEventListener('keydown', function(e) {
        const allowedKeys = ['Backspace', 'Delete', 'ArrowLeft', 'ArrowRight', 'Tab'];
        if (allowedKeys.includes(e.key)) return;
        
        if (!/^\d$/.test(e.key) && e.key !== '+') {
            e.preventDefault();
        }
    });
}

// Плавная прокрутка к якорям
function smoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;
            
            const target = document.querySelector(targetId);
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// Подсветка активного пункта меню
function highlightActiveMenu() {
    const currentLocation = location.pathname;
    const menuItems = document.querySelectorAll('.navbar-nav .nav-link');
    
    menuItems.forEach(item => {
        const href = item.getAttribute('href');
        if (href === currentLocation || 
            (currentLocation === '/' && href === '/') ||
            (currentLocation.includes(href) && href !== '/')) {
            item.classList.add('active');
        } else {
            item.classList.remove('active');
        }
    });
}

// Валидация форм (улучшенная)
function validateForms() {
    const forms = document.querySelectorAll('form:not([novalidate])');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;
            let firstInvalid = null;
            const errors = [];
            
            requiredFields.forEach(field => {
                field.classList.remove('is-invalid');
                
                if (!field.value.trim()) {
                    field.classList.add('is-invalid');
                    isValid = false;
                    errors.push(`Поле "${field.placeholder || field.name}" обязательно`);
                    if (!firstInvalid) firstInvalid = field;
                }
                
                // Валидация телефона
                if (field.type === 'tel' && field.value.trim()) {
                    const phoneRegex = /^\+7 \(\d{3}\) \d{3}-\d{2}-\d{2}$/;
                    if (!phoneRegex.test(field.value.trim())) {
                        field.classList.add('is-invalid');
                        isValid = false;
                        errors.push('Телефон должен быть в формате: +7 (999) 123-45-67');
                        if (!firstInvalid) firstInvalid = field;
                    }
                }
                
                // Валидация email
                if (field.type === 'email' && field.value.trim()) {
                    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                    if (!emailRegex.test(field.value.trim())) {
                        field.classList.add('is-invalid');
                        isValid = false;
                        errors.push('Введите корректный email');
                        if (!firstInvalid) firstInvalid = field;
                    }
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                
                // Показываем красивое сообщение
                const alertDiv = document.createElement('div');
                alertDiv.className = 'alert alert-danger alert-dismissible fade show';
                alertDiv.innerHTML = `
                    <strong>Ошибка!</strong> Пожалуйста, исправьте следующие ошибки:
                    <ul class="mb-0 mt-2">
                        ${errors.map(err => `<li>${err}</li>`).join('')}
                    </ul>
                    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                `;
                
                form.insertBefore(alertDiv, form.firstChild);
                
                if (firstInvalid) {
                    firstInvalid.focus();
                }
                
                // Автоматически скрываем через 5 секунд
                setTimeout(() => {
                    if (alertDiv.parentNode) {
                        alertDiv.remove();
                    }
                }, 5000);
            }
        });
    });
}

// Анимация появления элементов при прокрутке (улучшенная)
function initScrollAnimation() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -30px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                // Добавляем анимацию с небольшой задержкой
                setTimeout(() => {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }, 100);
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Сначала скрываем элементы
    document.querySelectorAll('.feature-card, .testimonial-card, .service-card, .blog-card').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });
}

// Ripple эффект для кнопок (улучшенный, не перекрывает текст)
function addRippleEffect() {
    const buttons = document.querySelectorAll('.btn:not(.btn-link)');
    
    buttons.forEach(button => {
        button.addEventListener('click', function(e) {
            // Убираем старый ripple
            const oldRipple = button.querySelector('.ripple');
            if (oldRipple) {
                oldRipple.remove();
            }
            
            const ripple = document.createElement('span');
            const rect = button.getBoundingClientRect();
            const size = Math.min(rect.width, rect.height) * 0.8;
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;
            
            ripple.style.width = ripple.style.height = size + 'px';
            ripple.style.left = x + 'px';
            ripple.style.top = y + 'px';
            ripple.classList.add('ripple');
            
            button.appendChild(ripple);
            
            setTimeout(() => {
                if (ripple.parentNode) {
                    ripple.remove();
                }
            }, 600);
        });
    });
}

// Добавление стилей для ripple эффекта (оптимизированный)
function addRippleStyles() {
    if (document.getElementById('ripple-styles')) return;
    
    const style = document.createElement('style');
    style.id = 'ripple-styles';
    style.textContent = `
        .btn {
            position: relative;
            overflow: hidden;
            transition: all 0.3s ease;
            z-index: 1;
        }
        
        .ripple {
            position: absolute;
            border-radius: 50%;
            background-color: rgba(255, 255, 255, 0.3);
            transform: scale(0);
            animation: ripple-animation 0.6s ease-out;
            pointer-events: none;
            z-index: 0;
        }
        
        @keyframes ripple-animation {
            0% {
                transform: scale(0);
                opacity: 0.5;
            }
            100% {
                transform: scale(4);
                opacity: 0;
            }
        }
        
        /* Убеждаемся что текст кнопки выше ripple */
        .btn span, .btn i, .btn::before {
            position: relative;
            z-index: 2;
        }
    `;
    document.head.appendChild(style);
}

// Фиксированная шапка с эффектом
function initStickyHeader() {
    const navbar = document.querySelector('.navbar');
    if (!navbar) return;
    
    let lastScroll = 0;
    
    window.addEventListener('scroll', function() {
        const currentScroll = window.scrollY;
        
        if (currentScroll > 50) {
            navbar.classList.add('navbar-scrolled');
            navbar.style.backdropFilter = 'blur(10px)';
            navbar.style.backgroundColor = 'rgba(26, 26, 26, 0.95)';
        } else {
            navbar.classList.remove('navbar-scrolled');
            navbar.style.backdropFilter = 'none';
            navbar.style.backgroundColor = 'var(--primary-dark)';
        }
        
        // Скрываем/показываем шапку при скролле
        if (currentScroll > lastScroll && currentScroll > 200) {
            // Скролл вниз - прячем
            navbar.style.transform = 'translateY(-100%)';
        } else {
            // Скролл вверх - показываем
            navbar.style.transform = 'translateY(0)';
        }
        
        lastScroll = currentScroll;
    });
}

// Предзагрузка изображений с Lazy Loading
function initLazyLoading() {
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    if (img.dataset.src) {
                        img.src = img.dataset.src;
                        img.classList.add('loaded');
                    }
                    imageObserver.unobserve(img);
                }
            });
        });
        
        document.querySelectorAll('img[data-src]').forEach(img => {
            imageObserver.observe(img);
        });
    } else {
        // Fallback для старых браузеров
        document.querySelectorAll('img[data-src]').forEach(img => {
            img.src = img.dataset.src;
        });
    }
}

// Обработка ошибок загрузки изображений
function handleImageErrors() {
    document.addEventListener('error', function(e) {
        if (e.target.tagName === 'IMG') {
            e.target.src = 'data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'100%25\' height=\'100%25\' viewBox=\'0 0 100 100\'%3E%3Crect width=\'100\' height=\'100\' fill=\'%23f8f9fa\'/%3E%3Ctext x=\'50\' y=\'50\' font-family=\'Arial\' font-size=\'14\' fill=\'%23b79a5e\' text-anchor=\'middle\' dy=\'.3em\'%3E🚛%3C/text%3E%3C/svg%3E';
            e.target.classList.add('img-error');
        }
    }, true);
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    // Фиксированная шапка
    initStickyHeader();
    
    // Анимации
    animateNumbers();
    smoothScroll();
    highlightActiveMenu();
    initScrollAnimation();
    
    // Маска для телефона
    const phoneInputs = document.querySelectorAll('input[type="tel"]');
    phoneInputs.forEach(input => {
        phoneMask(input);
    });
    
    // Валидация форм
    validateForms();
    
    // Ripple эффект
    addRippleEffect();
    addRippleStyles();
    
    // Lazy loading
    initLazyLoading();
    handleImageErrors();
});

// Оптимизация производительности
window.addEventListener('load', function() {
    // Убираем классы загрузки
    document.body.classList.add('loaded');
    
    // Предзагружаем важные изображения
    const criticalImages = document.querySelectorAll('img:not([data-src])');
    criticalImages.forEach(img => {
        if (img.complete) {
            img.classList.add('loaded');
        }
    });
});