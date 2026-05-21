from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Avg, Count
from .models import Review, ReviewVote
from services.models import Service
from .forms import ReviewForm

class ReviewListView(ListView):
    """Список всех отзывов"""
    model = Review
    template_name = 'reviews/review_list.html'
    context_object_name = 'reviews'
    paginate_by = 10
    
    def get_queryset(self):
        return Review.objects.filter(status='approved').select_related('user', 'service')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Статистика по отзывам
        context['total_reviews'] = Review.objects.filter(status='approved').count()
        context['avg_rating'] = Review.objects.filter(status='approved').aggregate(
            avg=Avg('rating')
        )['avg'] or 0
        
        # Распределение оценок
        context['rating_distribution'] = []
        for i in range(5, 0, -1):
            count = Review.objects.filter(status='approved', rating=i).count()
            percentage = (count / context['total_reviews'] * 100) if context['total_reviews'] > 0 else 0
            context['rating_distribution'].append({
                'stars': i,
                'count': count,
                'percentage': round(percentage)
            })
        
        return context


class ReviewDetailView(DetailView):
    """Детальная страница отзыва"""
    model = Review
    template_name = 'reviews/review_detail.html'
    context_object_name = 'review'
    
    def get_queryset(self):
        return Review.objects.filter(status='approved').select_related('user', 'service')


class ReviewCreateView(CreateView):
    """Создание нового отзыва"""
    model = Review
    form_class = ReviewForm
    template_name = 'reviews/review_form.html'
    success_url = reverse_lazy('reviews:review_list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    def get_initial(self):
        initial = super().get_initial()
        # Если передан ID услуги в GET параметре
        service_id = self.request.GET.get('service')
        if service_id:
            try:
                service = Service.objects.get(id=service_id)
                initial['service'] = service
            except Service.DoesNotExist:
                pass
        return initial
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['services'] = Service.objects.filter(is_active=True)
        return context
    
    def form_valid(self, form):
        messages.success(self.request, 'Спасибо за отзыв! Он будет опубликован после проверки модератором.')
        return super().form_valid(form)


class ServiceReviewListView(ListView):
    """Отзывы по конкретной услуге"""
    template_name = 'reviews/service_reviews.html'
    context_object_name = 'reviews'
    paginate_by = 5
    
    def get_queryset(self):
        self.service = get_object_or_404(Service, slug=self.kwargs['slug'])
        return Review.objects.filter(
            service=self.service, 
            status='approved'
        ).select_related('user')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['service'] = self.service
        context['avg_rating'] = self.get_queryset().aggregate(avg=Avg('rating'))['avg'] or 0
        context['total_reviews'] = self.get_queryset().count()
        return context


def vote_review(request, review_id, vote_type):
    """Голосование за полезность отзыва"""
    review = get_object_or_404(Review, id=review_id, status='approved')
    
    # Определяем сессию для анонимных пользователей
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key
    
    # Проверяем, голосовал ли уже пользователь
    if request.user.is_authenticated:
        existing_vote = ReviewVote.objects.filter(
            review=review, user=request.user
        ).first()
    else:
        existing_vote = ReviewVote.objects.filter(
            review=review, session_key=session_key
        ).first()
    
    if existing_vote:
        if existing_vote.vote == vote_type:
            # Если голос тот же - удаляем (отмена голоса)
            existing_vote.delete()
            if vote_type == 'helpful':
                review.helpful_count -= 1
                review.save()
            messages.info(request, 'Ваш голос удален')
        else:
            # Если голос другой - меняем
            existing_vote.vote = vote_type
            existing_vote.save()
            messages.success(request, 'Ваш голос изменен')
    else:
        # Создаем новый голос
        vote = ReviewVote(
            review=review,
            vote=vote_type
        )
        if request.user.is_authenticated:
            vote.user = request.user
        else:
            vote.session_key = session_key
        vote.save()
        
        if vote_type == 'helpful':
            review.helpful_count += 1
            review.save()
        
        messages.success(request, 'Спасибо за ваш голос!')
    
    return redirect(request.META.get('HTTP_REFERER', 'reviews:review_list'))
