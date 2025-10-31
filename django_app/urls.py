from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from tracker import views

router = routers.DefaultRouter()
router.register(r'products', views.ProductViewSet)
router.register(r'price-history', views.PriceHistoryViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
]