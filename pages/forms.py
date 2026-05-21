from django import forms
from django.core.validators import RegexValidator
from .models import ContactRequest
from services.models import Service
from calculator.models import CargoType
from vehicles.models import VehicleType


phone_validator = RegexValidator(
    regex=r'^\+7 \(\d{3}\) \d{3}-\d{2}-\d{2}$',
    message='Телефон должен быть в формате: +7 (999) 123-45-67'
)


class ContactForm(forms.ModelForm):
    phone = forms.CharField(
        validators=[phone_validator],
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7 (999) 123-45-67', 'type': 'tel'})
    )
    
    class Meta:
        model = ContactRequest
        fields = ['name', 'phone', 'email', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ваше имя'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'your@email.ru'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Ваше сообщение'}),
        }


class OrderForm(forms.ModelForm):
    name = forms.CharField(
        label='Ваше имя *',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Иван Иванов'})
    )
    
    phone = forms.CharField(
        label='Телефон *',
        validators=[phone_validator],
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7 (999) 123-45-67', 'type': 'tel'})
    )
    
    email = forms.EmailField(
        label='Email',
        required=False,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ivan@mail.ru'})
    )
    
    from_city = forms.CharField(
        label='Откуда *',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Москва'})
    )
    
    to_city = forms.CharField(
        label='Куда *',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Санкт-Петербург'})
    )
    
    cargo_weight = forms.DecimalField(
        label='Вес груза (кг) *',
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '5000', 'step': '100'})
    )
    
    service = forms.ModelChoiceField(
        label='Услуга *',
        queryset=Service.objects.filter(is_active=True),
        empty_label='-- Выберите услугу --',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    cargo_type = forms.ModelChoiceField(
        label='Тип груза *',
        queryset=CargoType.objects.filter(is_active=True),
        empty_label='-- Выберите тип груза --',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    vehicle = forms.ModelChoiceField(
        label='Рекомендуемый транспорт',
        queryset=VehicleType.objects.filter(is_active=True),
        empty_label='-- Автоматически --',
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    message = forms.CharField(
        label='Дополнительная информация',
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Особые пожелания или требования'})
    )
    
    class Meta:
        model = ContactRequest
        fields = ['name', 'phone', 'email', 'from_city', 'to_city', 'cargo_weight', 'service', 'cargo_type', 'vehicle', 'message']