from django.urls import path
from . import views
from .views import PostListView, PostByCategoryView, PostDetailView

urlpatterns = [
    path('', PostListView.as_view(), name='post_list'),
    path('category/<slug:slug>/', PostByCategoryView.as_view(), name='post_by_category'),
    path('<slug:slug>/', PostDetailView.as_view(), name='post_detail'),
]