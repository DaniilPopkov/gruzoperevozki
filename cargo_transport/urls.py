from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from pages.views import HomeView, AboutView, ContactsView, OrderView, OrderSuccessView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', HomeView.as_view(), name='home'),
    path('about/', AboutView.as_view(), name='about'),
    path('contacts/', ContactsView.as_view(), name='contacts'),
    path('order/', OrderView.as_view(), name='order'),
    path('order/success/', OrderSuccessView.as_view(), name='order_success'),
    path('services/', include(('services.urls', 'services'), namespace='services')),
    path('blog/', include('blog.urls')),
    path('calculator/', include(('calculator.urls', 'calculator'), namespace='calculator')),
    path('users/', include('users.urls')),
    path('reviews/', include('reviews.urls')),
    path('vehicles/', include('vehicles.urls')),
    path('chatbot/', include('chatbot.urls')),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = 'pages.views.handler404'