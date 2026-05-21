from django.urls import path
from . import views

app_name = 'calculator'

urlpatterns = [
    path('', views.CalculatorView.as_view(), name='calculator'),
    path('calculation/<int:calc_id>/', views.calculation_detail_view, name='calculation_detail'),
    path('calculation/<int:calc_id>/repeat/', views.repeat_calculation_view, name='repeat_calculation'),
]