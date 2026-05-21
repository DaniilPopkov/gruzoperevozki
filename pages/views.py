from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import TemplateView, FormView
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.http import JsonResponse
from services.models import Service
from blog.models import Post
from reviews.models import Review
from calculator.models import CargoType
from vehicles.models import VehicleType
from django.db.models import Avg, Count
from .forms import ContactForm, OrderForm
from .utils import send_new_order_notification, send_order_confirmation_to_client, send_cancellation_request_notification
from .models import ContactRequest


class HomeView(TemplateView):
    template_name = 'home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['services'] = Service.objects.filter(is_active=True)[:3]
        context['posts'] = Post.objects.filter(is_published=True)[:3]
        context['reviews'] = Review.objects.filter(status='approved').order_by('-created_at')[:3]
        
        review_stats = Review.objects.filter(status='approved').aggregate(
            avg_rating=Avg('rating'),
            total_reviews=Count('id')
        )
        context['avg_rating'] = review_stats['avg_rating'] or 0
        context['total_reviews'] = review_stats['total_reviews'] or 0
        return context


class AboutView(TemplateView):
    template_name = 'about.html'


class ContactsView(FormView):
    template_name = 'contacts.html'
    form_class = ContactForm
    success_url = reverse_lazy('contacts')
    
    def form_valid(self, form):
        form.save()
        messages.success(self.request, 'Спасибо! Ваше сообщение отправлено.')
        return super().form_valid(form)


class OrderView(FormView):
    template_name = 'order.html'
    form_class = OrderForm
    success_url = reverse_lazy('order_success')
    
    def get_initial(self):
        initial = super().get_initial()
        
        if self.request.GET.get('from_city'):
            initial['from_city'] = self.request.GET.get('from_city')
        if self.request.GET.get('to_city'):
            initial['to_city'] = self.request.GET.get('to_city')
        
        if self.request.GET.get('weight'):
            try:
                initial['cargo_weight'] = float(self.request.GET.get('weight'))
            except:
                initial['cargo_weight'] = self.request.GET.get('weight')
        
        if self.request.GET.get('service'):
            try:
                service_id = int(self.request.GET.get('service'))
                service = Service.objects.get(id=service_id, is_active=True)
                initial['service'] = service
            except Exception as e:
                print(f"Ошибка загрузки услуги: {e}")
        
        if self.request.GET.get('cargo_type'):
            try:
                cargo_type_id = int(self.request.GET.get('cargo_type'))
                cargo_type = CargoType.objects.get(id=cargo_type_id, is_active=True)
                initial['cargo_type'] = cargo_type
            except Exception as e:
                print(f"Ошибка загрузки типа груза: {e}")
        
        return initial
    
    def form_valid(self, form):
        order = form.save()
        
        try:
            send_new_order_notification(order)
            if order.email:
                send_order_confirmation_to_client(order)
        except Exception as e:
            print(f"Email error: {e}")
        
        self.request.session['last_order_id'] = order.id
        messages.success(self.request, 'Заявка успешно отправлена!')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Пожалуйста, исправьте ошибки в форме.')
        return super().form_invalid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['services'] = Service.objects.filter(is_active=True)
        context['cargo_types'] = CargoType.objects.filter(is_active=True)
        return context


class OrderSuccessView(TemplateView):
    template_name = 'order_success.html'


@login_required
def order_history(request):
    if request.user.is_staff:
        orders = ContactRequest.objects.all().order_by('-created_at')
    else:
        orders = ContactRequest.objects.filter(email=request.user.email).order_by('-created_at')
    
    context = {
        'orders': orders,
        'is_admin': request.user.is_staff,
    }
    return render(request, 'order_history.html', context)


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(ContactRequest, id=order_id)
    
    if not request.user.is_staff and order.email != request.user.email:
        messages.error(request, 'У вас нет доступа к этому заказу')
        return redirect('order_history')
    
    context = {
        'order': order,
        'is_admin': request.user.is_staff,
    }
    return render(request, 'order_detail.html', context)


@login_required
def cancel_request(request, order_id):
    order = get_object_or_404(ContactRequest, id=order_id)
    
    if not request.user.is_staff and order.email != request.user.email:
        messages.error(request, 'У вас нет доступа к этому заказу')
        return redirect('order_history')
    
    if order.status not in ['new', 'in_progress']:
        messages.error(request, 'Этот заказ уже нельзя отменить')
        return redirect('order_detail', order_id=order.id)
    
    if request.method == 'POST':
        reason = request.POST.get('reason', '')
        order.status = 'pending_cancel'
        order.cancellation_reason = reason
        order.cancellation_requested_at = timezone.now()
        order.save()
        
        try:
            send_cancellation_request_notification(order)
        except Exception as e:
            print(f"Email error: {e}")
        
        messages.success(request, f'Запрос на отмену заказа #{order.id} отправлен. Менеджер свяжется с вами.')
        return redirect('order_detail', order_id=order.id)
    
    return render(request, 'users/cancel_request.html', {'order': order})


def recommend_vehicle_api(request):
    weight = request.GET.get('weight')
    if weight:
        weight = float(weight)
        vehicle = VehicleType.objects.filter(capacity_kg__gte=weight, is_active=True).order_by('capacity_kg').first()
        if vehicle:
            return JsonResponse({'vehicle_id': vehicle.id, 'vehicle_name': vehicle.name})
    return JsonResponse({'vehicle_id': None})


def handler404(request, exception):
    return render(request, '404.html', status=404)