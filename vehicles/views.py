from django.shortcuts import render, get_object_or_404
from .models import VehicleType, CargoType  # Замените Vehicle на VehicleType

def vehicle_list(request):
    vehicles = VehicleType.objects.filter(is_active=True)  # VehicleType вместо Vehicle
    cargo_types = CargoType.objects.filter(is_active=True)
    current_cargo = None
    
    context = {
        'vehicles': vehicles,
        'cargo_types': cargo_types,
        'current_cargo': current_cargo,
    }
    return render(request, 'vehicles/vehicle_list.html', context)

def vehicles_by_cargo(request, cargo_slug):
    cargo = get_object_or_404(CargoType, slug=cargo_slug, is_active=True)
    vehicles = VehicleType.objects.filter(suitable_cargo_types=cargo, is_active=True)
    cargo_types = CargoType.objects.filter(is_active=True)
    
    context = {
        'vehicles': vehicles,
        'cargo_types': cargo_types,
        'current_cargo': cargo,
    }
    return render(request, 'vehicles/vehicle_list.html', context)

def vehicle_detail(request, slug):
    vehicle = get_object_or_404(VehicleType, slug=slug, is_active=True)  # VehicleType
    context = {
        'vehicle': vehicle,
    }
    return render(request, 'vehicles/vehicle_detail.html', context)