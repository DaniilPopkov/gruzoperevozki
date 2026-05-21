from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.views.generic import CreateView
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView
from django.utils import timezone
from .forms import RegistrationForm, LoginForm, ProfileForm
from pages.models import ContactRequest
from pages.utils import send_cancellation_request_notification


class RegisterView(CreateView):
    """Регистрация пользователя"""
    form_class = RegistrationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('login')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Регистрация прошла успешно! Теперь вы можете войти.')
        return response


class CustomLoginView(LoginView):
    """Вход пользователя"""
    form_class = LoginForm
    template_name = 'users/login.html'
    
    def get_success_url(self):
        return reverse_lazy('profile')
    
    def form_valid(self, form):
        messages.success(self.request, 'Вы успешно вошли в систему!')
        return super().form_valid(form)


def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.success(request, 'Вы вышли из системы.')
    return redirect('home')


@login_required
def profile_view(request):
    """Личный кабинет пользователя"""
    orders = ContactRequest.objects.filter(email=request.user.email).order_by('-created_at')
    context = {
        'orders': orders,
        'active_tab': 'profile',
        'is_admin': request.user.is_staff,
    }
    return render(request, 'users/profile.html', context)


@login_required
def profile_edit_view(request):
    """Редактирование профиля"""
    try:
        profile = request.user.profile
    except:
        from .models import Profile
        profile = Profile.objects.create(user=request.user)
    
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлён!')
            return redirect('profile')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = ProfileForm(instance=profile, user=request.user)
    
    context = {
        'form': form,
        'active_tab': 'edit',
        'is_admin': request.user.is_staff,
    }
    return render(request, 'users/profile_edit.html', context)


@login_required
def order_history_view(request):
    """История заказов"""
    if request.user.is_staff:
        orders = ContactRequest.objects.all().order_by('-created_at')
    else:
        orders = ContactRequest.objects.filter(email=request.user.email).order_by('-created_at')
    
    context = {
        'orders': orders,
        'active_tab': 'orders',
        'is_admin': request.user.is_staff,
    }
    return render(request, 'users/order_history.html', context)


@login_required
def order_detail_view(request, order_id):
    """Детали заказа"""
    if request.user.is_staff:
        order = get_object_or_404(ContactRequest, id=order_id)
    else:
        order = get_object_or_404(ContactRequest, id=order_id, email=request.user.email)
    
    context = {
        'order': order,
        'active_tab': 'orders',
        'is_admin': request.user.is_staff,
    }
    return render(request, 'users/order_detail.html', context)


@login_required
def order_delete_view(request, order_id):
    """Удаление заказа (только для администратора)"""
    if not request.user.is_staff:
        messages.error(request, 'У вас нет прав для удаления заказа.')
        return redirect('order_detail', order_id=order_id)
    
    order = get_object_or_404(ContactRequest, id=order_id)
    order.delete()
    messages.success(request, f'Заказ #{order_id} успешно удалён.')
    return redirect('order_history')


@login_required
def request_cancellation(request, order_id):
    """Пользователь запрашивает отмену заказа"""
    order = get_object_or_404(ContactRequest, id=order_id, email=request.user.email)
    
    # Проверка статуса
    if order.status == 'completed':
        messages.error(request, 'Этот заказ уже выполнен. Отмена невозможна.')
        return redirect('order_detail', order_id=order_id)
    
    if order.status == 'cancelled':
        messages.error(request, 'Этот заказ уже отменён.')
        return redirect('order_detail', order_id=order_id)
    
    if order.status == 'pending_cancel':
        messages.warning(request, 'Запрос на отмену уже отправлен. Ожидайте решения администратора.')
        return redirect('order_detail', order_id=order_id)
    
    if request.method == 'POST':
        reason = request.POST.get('reason', '').strip()
        if not reason:
            messages.error(request, 'Пожалуйста, укажите причину отмены.')
            return redirect('order_detail', order_id=order_id)
        
        order.status = 'pending_cancel'
        order.cancellation_requested_at = timezone.now()
        order.cancellation_reason = reason
        order.save()
        
        # Отправляем уведомление админу
        try:
            send_cancellation_request_notification(order)
        except Exception as e:
            print(f"Ошибка отправки уведомления: {e}")
        
        messages.success(request, 'Запрос на отмену отправлен. Администратор рассмотрит его в ближайшее время.')
        return redirect('order_detail', order_id=order_id)
    
    return render(request, 'users/cancel_request.html', {'order': order})


@user_passes_test(lambda u: u.is_staff)
def cancel_request_approve(request, order_id):
    """Админ одобряет отмену заказа"""
    order = get_object_or_404(ContactRequest, id=order_id)
    
    if order.status == 'pending_cancel':
        order.status = 'cancelled'
        order.save()
        messages.success(request, f' Заказ #{order.id} отменён.')
    else:
        messages.error(request, 'Нет активного запроса на отмену.')
    
    return redirect('admin:pages_contactrequest_changelist')


@user_passes_test(lambda u: u.is_staff)
def cancel_request_reject(request, order_id):
    """Админ отклоняет отмену заказа"""
    order = get_object_or_404(ContactRequest, id=order_id)
    
    if order.status == 'pending_cancel':
        order.status = 'in_progress'
        order.cancellation_reason = ''
        order.cancellation_requested_at = None
        order.save()
        messages.success(request, f' Запрос на отмену заказа #{order.id} отклонён.')
    else:
        messages.error(request, 'Нет активного запроса на отмену.')
    
    return redirect('admin:pages_contactrequest_changelist')

