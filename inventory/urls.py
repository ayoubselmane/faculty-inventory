from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'inventory'

# API Router
router = DefaultRouter()
router.register(r'places', views.PlaceViewSet)
router.register(r'categories', views.CategoryViewSet)
router.register(r'products', views.ProductViewSet)
router.register(r'stock-entries', views.StockEntryViewSet)
router.register(r'inventory-items', views.InventoryItemViewSet)
router.register(r'transfers', views.TransferViewSet)
router.register(r'reports', views.StockReportViewSet, basename='reports')

urlpatterns = [
    # API endpoints
    path('', include(router.urls)),
]
