from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import (
    Place, Category, CategorySequence, Product,
    StockEntry, InventoryItem, Transfer, TransferItem
)
from .serializers import (
    PlaceSerializer, CategorySerializer, CategorySequenceSerializer,
    ProductSerializer, StockEntrySerializer, InventoryItemSerializer,
    TransferSerializer, TransferItemSerializer, TransferCompleteSerializer,
    StockByPlaceSerializer
)


class PlaceViewSet(viewsets.ModelViewSet):
    """ViewSet for managing places/storage locations"""
    queryset = Place.objects.all()
    serializer_class = PlaceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'code', 'responsible_name']
    ordering_fields = ['name', 'code', 'created_at']
    ordering = ['-is_main_warehouse', 'name']

    @action(detail=True, methods=['get'])
    def stock(self, request, pk=None):
        """Get stock summary for a specific place"""
        place = self.get_object()
        items = InventoryItem.objects.filter(
            current_place=place,
            status='available'
        ).select_related('product', 'product__category')

        # Group by product
        stock_data = {}
        for item in items:
            product_id = item.product.id
            if product_id not in stock_data:
                stock_data[product_id] = {
                    'product_id': product_id,
                    'product_name': item.product.name,
                    'category': item.product.category.name,
                    'items': []
                }
            stock_data[product_id]['items'].append({
                'id': item.id,
                'inventory_code': item.inventory_code,
                'status': item.status
            })

        return Response({
            'place': PlaceSerializer(place).data,
            'products': list(stock_data.values()),
            'total_items': items.count()
        })


class CategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for managing product categories"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'code']
    ordering_fields = ['name', 'code', 'created_at']
    ordering = ['name']


class ProductViewSet(viewsets.ModelViewSet):
    """ViewSet for managing products"""
    queryset = Product.objects.select_related('category').all()
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category']
    search_fields = ['name', 'description', 'specifications']
    ordering_fields = ['name', 'created_at']
    ordering = ['category', 'name']

    @action(detail=True, methods=['get'])
    def available_items(self, request, pk=None):
        """Get available items for this product in the main warehouse"""
        product = self.get_object()
        main_warehouse = Place.objects.filter(is_main_warehouse=True).first()
        
        items = InventoryItem.objects.filter(
            product=product,
            current_place=main_warehouse,
            status='available'
        )
        
        return Response({
            'product': ProductSerializer(product).data,
            'available_items': InventoryItemSerializer(items, many=True).data,
            'count': items.count()
        })


class StockEntryViewSet(viewsets.ModelViewSet):
    """ViewSet for managing stock entries"""
    queryset = StockEntry.objects.select_related('product', 'created_by').all()
    serializer_class = StockEntrySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['product', 'entry_date']
    search_fields = ['product__name', 'source', 'reference_number']
    ordering_fields = ['entry_date', 'created_at']
    ordering = ['-entry_date', '-created_at']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class InventoryItemViewSet(viewsets.ModelViewSet):
    """ViewSet for managing individual inventory items"""
    queryset = InventoryItem.objects.select_related('product', 'current_place', 'stock_entry').all()
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['current_place', 'status', 'product', 'product__category']
    search_fields = ['inventory_code', 'product__name']
    ordering_fields = ['inventory_code', 'created_at']
    ordering = ['-created_at']

    @action(detail=False, methods=['get'])
    def warehouse_stock(self, request):
        """Get all items currently in the main warehouse"""
        main_warehouse = Place.objects.filter(is_main_warehouse=True).first()
        if not main_warehouse:
            return Response({'error': 'Main warehouse not configured'}, status=status.HTTP_400_BAD_REQUEST)
        
        items = InventoryItem.objects.filter(
            current_place=main_warehouse,
            status='available'
        ).select_related('product', 'product__category')
        
        # Group by product
        products = {}
        for item in items:
            prod_id = item.product.id
            if prod_id not in products:
                products[prod_id] = {
                    'product': ProductSerializer(item.product).data,
                    'items': []
                }
            products[prod_id]['items'].append(InventoryItemSerializer(item).data)
        
        return Response({
            'warehouse': PlaceSerializer(main_warehouse).data,
            'products': list(products.values()),
            'total_items': items.count()
        })


class TransferViewSet(viewsets.ModelViewSet):
    """ViewSet for managing transfers"""
    queryset = Transfer.objects.select_related('from_place', 'to_place', 'requested_by').prefetch_related('items').all()
    serializer_class = TransferSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'from_place', 'to_place', 'transfer_date']
    search_fields = ['transfer_number', 'notes']
    ordering_fields = ['transfer_date', 'created_at']
    ordering = ['-transfer_date', '-created_at']

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Complete a transfer and assign inventory codes"""
        transfer = self.get_object()
        
        if transfer.status != 'pending':
            return Response(
                {'error': 'Only pending transfers can be completed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = TransferCompleteSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        # Update signatures if provided
        if 'from_signature' in serializer.validated_data:
            transfer.from_signature = serializer.validated_data['from_signature']
            transfer.from_signed_at = timezone.now()
        
        if 'to_signature' in serializer.validated_data:
            transfer.to_signature = serializer.validated_data['to_signature']
            transfer.to_signed_at = timezone.now()
        
        try:
            transfer.complete_transfer()
            return Response({
                'status': 'success',
                'message': 'Transfer completed successfully',
                'transfer': TransferSerializer(transfer).data
            })
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a pending transfer"""
        transfer = self.get_object()
        
        if transfer.status != 'pending':
            return Response(
                {'error': 'Only pending transfers can be cancelled'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        transfer.status = 'cancelled'
        transfer.save()
        
        return Response({
            'status': 'success',
            'message': 'Transfer cancelled',
            'transfer': TransferSerializer(transfer).data
        })

    @action(detail=False, methods=['post'])
    def create_bulk(self, request):
        """Create a transfer with multiple items"""
        from_place_id = request.data.get('from_place')
        to_place_id = request.data.get('to_place')
        item_ids = request.data.get('item_ids', [])
        
        if not from_place_id or not to_place_id:
            return Response(
                {'error': 'from_place and to_place are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not item_ids:
            return Response(
                {'error': 'At least one item is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from_place = get_object_or_404(Place, id=from_place_id)
        to_place = get_object_or_404(Place, id=to_place_id)
        
        # Validate items
        items = InventoryItem.objects.filter(
            id__in=item_ids,
            current_place=from_place,
            status='available'
        )
        
        if items.count() != len(item_ids):
            return Response(
                {'error': 'Some items are not available or not in the source place'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create transfer
        transfer = Transfer.objects.create(
            from_place=from_place,
            to_place=to_place,
            requested_by=request.user,
            transfer_date=request.data.get('transfer_date', timezone.now().date()),
            notes=request.data.get('notes', '')
        )
        
        # Add items
        for item in items:
            TransferItem.objects.create(
                transfer=transfer,
                inventory_item=item
            )
        
        return Response(
            TransferSerializer(transfer).data,
            status=status.HTTP_201_CREATED
        )


class StockReportViewSet(viewsets.ViewSet):
    """ViewSet for stock reports and summaries"""
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def by_place(self, request):
        """Get stock summary grouped by place"""
        places = Place.objects.all()
        results = []
        
        for place in places:
            items = InventoryItem.objects.filter(
                current_place=place,
                status='available'
            ).select_related('product', 'product__category')
            
            products = {}
            for item in items:
                prod_id = item.product.id
                if prod_id not in products:
                    products[prod_id] = {
                        'product_id': prod_id,
                        'product_name': item.product.name,
                        'category': item.product.category.name,
                        'quantity': 0,
                        'items': []
                    }
                products[prod_id]['quantity'] += 1
                products[prod_id]['items'].append({
                    'id': item.id,
                    'inventory_code': item.inventory_code
                })
            
            results.append({
                'place_id': place.id,
                'place_name': place.name,
                'place_code': place.code,
                'products': list(products.values()),
                'total_items': items.count()
            })
        
        return Response(results)

    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """Get stock summary grouped by category"""
        categories = Category.objects.all()
        results = []
        
        for category in categories:
            products = Product.objects.filter(category=category)
            total_items = InventoryItem.objects.filter(
                product__category=category,
                status='available'
            ).count()
            
            results.append({
                'category_id': category.id,
                'category_name': category.name,
                'category_code': category.code,
                'product_count': products.count(),
                'total_items': total_items
            })
        
        return Response(results)


