from vehicles.models import VehicleType, CargoType
import math


class VehicleSelector:
    """Умный подбор транспорта по весу и типу груза"""
    
    @classmethod
    def select_vehicle(cls, weight_kg: float, cargo_type: CargoType) -> VehicleType:
        vehicles = VehicleType.objects.filter(is_active=True)
        
        if cargo_type.requires_refrigerator:
            vehicles = vehicles.filter(body_type='refrigerator')
        else:
            vehicles = vehicles.filter(body_type__in=['tent', 'flatbed'])
        
        suitable = []
        for v in vehicles:
            if weight_kg <= v.capacity_kg:
                suitable.append(v)
        
        if not suitable:
            suitable = list(vehicles)
        
        return min(suitable, key=lambda v: v.price_per_km)
    
    @classmethod
    def get_vehicles_for_weight(cls, weight_kg: float, cargo_type: CargoType, limit: int = 3):
        vehicles = VehicleType.objects.filter(is_active=True)
        
        if cargo_type.requires_refrigerator:
            vehicles = vehicles.filter(body_type='refrigerator')
        else:
            vehicles = vehicles.filter(body_type__in=['tent', 'flatbed'])
        
        suitable = []
        for v in vehicles:
            if weight_kg <= v.capacity_kg:
                suitable.append(v)
        
        if not suitable:
            suitable = list(vehicles)
        
        suitable.sort(key=lambda v: v.price_per_km)
        return suitable[:limit]