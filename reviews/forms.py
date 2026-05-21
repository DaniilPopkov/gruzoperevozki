from django import forms
from .models import Review

class ReviewForm(forms.ModelForm):
    """Форма для добавления отзыва"""
    
    rating = forms.ChoiceField(
        label='Оценка',
        choices=[(i, '★' * i) for i in range(1, 6)],
        widget=forms.RadioSelect(attrs={'class': 'rating-radio'})
    )
    
    class Meta:
        model = Review
        fields = ['author_name', 'author_email', 'service', 'rating', 'title', 'content', 'pros', 'cons']
        widgets = {
            'author_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ваше имя'
            }),
            'author_email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'your@email.ru'
            }),
            'service': forms.Select(attrs={
                'class': 'form-select'
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Краткий заголовок отзыва'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Напишите подробный отзыв о нашей работе'
            }),
            'pros': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Что понравилось?'
            }),
            'cons': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Что можно улучшить?'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Если пользователь авторизован, предзаполняем имя
        if self.user and self.user.is_authenticated:
            self.fields['author_name'].initial = self.user.get_full_name() or self.user.username
            self.fields['author_email'].initial = self.user.email
            self.fields['author_name'].widget.attrs['readonly'] = True
    
    def save(self, commit=True):
        review = super().save(commit=False)
        
        # Если пользователь авторизован, связываем отзыв с ним
        if self.user and self.user.is_authenticated:
            review.user = self.user
        
        if commit:
            review.save()
        
        return review