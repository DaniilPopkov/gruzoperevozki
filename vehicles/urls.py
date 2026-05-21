from django.urls import path
from . import views

app_name = 'vehicles'

urlpatterns = [
    path('', views.vehicle_list, name='vehicle_list'),
    path('cargo/<slug:cargo_slug>/', views.vehicles_by_cargo, name='vehicles_by_cargo'),
    path('<slug:slug>/', views.vehicle_detail, name='vehicle_detail'),
]