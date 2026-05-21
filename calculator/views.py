from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import FormView
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import CalculatorForm
from .models import CalculationHistory
from vehicles.models import CargoType, VehicleType
from services.models import Service


class CalculatorView(FormView):
    template_name = 'calculator/calculator.html'
    form_class = CalculatorForm
    
    def get_initial(self):
        initial = super().get_initial()
        
        repeat_data = self.request.session.pop('repeat_calculation', None)
        if repeat_data:
            try:
                initial['from_city'] = repeat_data.get('from_city', '')
                initial['to_city'] = repeat_data.get('to_city', '')
                initial['distance'] = repeat_data.get('distance')
                initial['weight'] = repeat_data.get('weight')
                if repeat_data.get('service_id'):
                    initial['service'] = Service.objects.get(id=repeat_data['service_id'])
                if repeat_data.get('cargo_type_id'):
                    initial['cargo_type'] = CargoType.objects.get(id=repeat_data['cargo_type_id'])
                messages.info(self.request, 'Данные предыдущего расчета загружены.')
            except Exception:
                pass
        
        service_id = self.request.GET.get('service')
        if service_id and not initial.get('service'):
            try:
                initial['service'] = Service.objects.get(id=service_id)
            except Exception:
                pass
        
        return initial
    
    def form_valid(self, form):
        from_city = form.cleaned_data['from_city'].strip()
        to_city = form.cleaned_data['to_city'].strip()
        distance = form.cleaned_data['distance']
        weight = float(form.cleaned_data['weight'])
        service = form.cleaned_data['service']
        cargo_type = form.cleaned_data['cargo_type']
        
        price_per_km = float(service.price_per_km) if service.price_per_km else 50
        price_per_kg = float(service.price_per_kg) if service.price_per_kg else 0
        min_price = float(service.min_price) if service.min_price else 0
        
        base_price = (distance * price_per_km) + (weight * price_per_kg)
        
        if min_price > 0 and base_price < min_price:
            base_price = min_price
        
        coefficient = float(cargo_type.coefficient)
        final_price = round(base_price * coefficient)
        base_price = round(base_price)
        
        recommended_vehicles = VehicleType.objects.filter(is_active=True, body_type='refrigerator')[:3]
        
        breakdown = {
            'from_city': from_city,
            'to_city': to_city,
            'distance': distance,
            'weight': weight,
            'service': {
                'id': service.id,
                'name': service.title,
                'price_per_km': price_per_km,
                'price_per_kg': price_per_kg,
                'min_price': min_price,
            },
            'cargo_type': {
                'id': cargo_type.id,  
                'name': cargo_type.name,
                'coefficient': coefficient,
            },
            'base_price': base_price,
            'final_price': final_price,
            'recommended_vehicles': [
                {'id': v.id, 'name': v.name, 'capacity': v.capacity_kg, 'body_type': v.get_body_type_display()}
                for v in recommended_vehicles
            ]
        }
        
        if self.request.user.is_authenticated:
            CalculationHistory.objects.create(
                user=self.request.user,
                from_city=from_city,
                to_city=to_city,
                distance=distance,
                weight=weight,
                service=service,
                cargo_type=cargo_type,
                base_price=base_price,
                coefficient=coefficient,
                final_price=final_price,
                details=breakdown
            )
        else:
            if not self.request.session.session_key:
                self.request.session.create()
            CalculationHistory.objects.create(
                session_key=self.request.session.session_key,
                from_city=from_city,
                to_city=to_city,
                distance=distance,
                weight=weight,
                service=service,
                cargo_type=cargo_type,
                base_price=base_price,
                coefficient=coefficient,
                final_price=final_price,
                details=breakdown
            )
        
        context = self.get_context_data()
        context['result'] = breakdown
        messages.success(self.request, f'Расчёт выполнен!')
        return render(self.request, self.template_name, context)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['services'] = Service.objects.filter(is_active=True)
        context['cargo_types'] = CargoType.objects.filter(is_active=True)
        
        if self.request.user.is_authenticated:
            context['history'] = CalculationHistory.objects.filter(
                user=self.request.user
            ).order_by('-created_at')[:5]
        else:
            context['history'] = []
        
        return context


@login_required
def calculation_detail_view(request, calc_id):
    calc = get_object_or_404(CalculationHistory, id=calc_id, user=request.user)
    return render(request, 'calculator/calculator_detail.html', {'calc': calc})


@login_required
def repeat_calculation_view(request, calc_id):
    calc = get_object_or_404(CalculationHistory, id=calc_id, user=request.user)
    request.session['repeat_calculation'] = {
        'from_city': calc.from_city,
        'to_city': calc.to_city,
        'distance': calc.distance,
        'weight': float(calc.weight),
        'service_id': calc.service_id,
        'cargo_type_id': calc.cargo_type_id,
    }
    messages.info(request, 'Данные расчета загружены')
    return redirect('calculator:calculator')