from django import forms
from vehicles.models import CargoType
from services.models import Service


class CalculatorForm(forms.Form):
    from_city = forms.CharField(
        label='Откуда',
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Москва'
        })
    )
    to_city = forms.CharField(
        label='Куда',
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Санкт-Петербург'
        })
    )
    distance = forms.IntegerField(
        label='Расстояние (км)',
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': '700'
        })
    )
    weight = forms.DecimalField(
        label='Вес груза (кг)',
        min_value=1,
        max_value=25000,
        widget=forms.NumberInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': '5000'
        })
    )
    service = forms.ModelChoiceField(
        label='Услуга',
        queryset=Service.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-select form-select-lg'})
    )
    cargo_type = forms.ModelChoiceField(
        label='Тип груза',
        queryset=CargoType.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-select form-select-lg'})
    )
    
    def clean(self):
        cleaned_data = super().clean()
        from_city = cleaned_data.get('from_city', '').strip()
        to_city = cleaned_data.get('to_city', '').strip()
        if from_city and to_city and from_city.lower() == to_city.lower():
            raise forms.ValidationError('Города отправления и назначения не могут совпадать')
        return cleaned_data