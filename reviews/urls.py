from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    path('', views.ReviewListView.as_view(), name='review_list'),
    path('add/', views.ReviewCreateView.as_view(), name='review_create'),
    path('<int:pk>/', views.ReviewDetailView.as_view(), name='review_detail'),
    path('service/<slug:slug>/', views.ServiceReviewListView.as_view(), name='service_reviews'),
    path('<int:review_id>/vote/<str:vote_type>/', views.vote_review, name='vote_review'),
]