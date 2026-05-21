# services/views.py

from django.views.generic import ListView, DetailView
from .models import Service
from reviews.models import Review
from django.db.models import Avg


class ServiceListView(ListView):
    model = Service
    template_name = 'services/service_list.html'
    context_object_name = 'services'
    
    def get_queryset(self):
        return Service.objects.filter(is_active=True)


class ServiceDetailView(DetailView):
    model = Service
    template_name = 'services/service_detail.html'
    context_object_name = 'service'
    
    def get_object(self):
        obj = super().get_object()
        obj.views += 1
        obj.save()
        return obj
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cargo_types'] = self.object.cargo_types.filter(is_active=True)
        context['recommended_vehicles'] = self.object.recommended_vehicles.filter(is_active=True)[:4]
        context['other_services'] = Service.objects.filter(is_active=True).exclude(id=self.object.id)[:4]
        
        # Отзывы
        reviews = Review.objects.filter(
            service=self.object, status='approved'
        ).order_by('-created_at')[:5]
        context['reviews'] = reviews
        context['reviews_count'] = Review.objects.filter(service=self.object, status='approved').count()
        context['avg_rating'] = Review.objects.filter(service=self.object, status='approved').aggregate(avg=Avg('rating'))['avg'] or 0
        
        return context