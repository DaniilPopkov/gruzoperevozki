from django.urls import path
from . import views

app_name = 'pages'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('contacts/', views.ContactsView.as_view(), name='contacts'),
    path('order/', views.OrderView.as_view(), name='order'),
    path('order/success/', views.OrderSuccessView.as_view(), name='order_success'),
    path('order/history/', views.order_history, name='order_history'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('order/<int:order_id>/cancel/', views.cancel_request, name='cancel_request'),
    path('api/recommend-vehicle/', views.recommend_vehicle_api, name='recommend_vehicle'),
]