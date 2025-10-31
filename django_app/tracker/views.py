# tracker/views.py
from rest_framework import viewsets
from .models import Product, PriceHistory
from .serializers import ProductSerializer, PriceHistorySerializer

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

class PriceHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PriceHistory.objects.all()
    serializer_class = PriceHistorySerializer