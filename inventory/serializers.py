from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Place, Category, CategorySequence, Product, 
    StockEntry, InventoryItem, Transfer, TransferItem
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class PlaceSerializer(serializers.ModelSerializer):
    item_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Place
        fields = '__all__'
    
    def get_item_count(self, obj):
        return obj.items.filter(status='available').count()


class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = '__all__'
    
    def get_product_count(self, obj):
        return obj.products.count()


class CategorySequenceSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = CategorySequence
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_code = serializers.CharField(source='category.code', read_only=True)
    total_quantity = serializers.SerializerMethodField()
    available_quantity = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = '__all__'
    
    def get_total_quantity(self, obj):
        return obj.items.count()
    
    def get_available_quantity(self, obj):
        return obj.items.filter(status='available', current_place__is_main_warehouse=True).count()


class StockEntrySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = StockEntry
        fields = '__all__'
        read_only_fields = ['created_by', 'created_at', 'updated_at']


class InventoryItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_category = serializers.CharField(source='product.category.name', read_only=True)
    place_name = serializers.CharField(source='current_place.name', read_only=True)
    place_code = serializers.CharField(source='current_place.code', read_only=True)
    
    class Meta:
        model = InventoryItem
        fields = '__all__'
        read_only_fields = ['inventory_code', 'created_at', 'updated_at']


class TransferItemSerializer(serializers.ModelSerializer):
    inventory_code = serializers.CharField(source='inventory_item.inventory_code', read_only=True)
    product_name = serializers.CharField(source='inventory_item.product.name', read_only=True)
    
    class Meta:
        model = TransferItem
        fields = '__all__'
        read_only_fields = ['created_at']


class TransferSerializer(serializers.ModelSerializer):
    items = TransferItemSerializer(many=True, read_only=True)
    from_place_name = serializers.CharField(source='from_place.name', read_only=True)
    to_place_name = serializers.CharField(source='to_place.name', read_only=True)
    requested_by_name = serializers.CharField(source='requested_by.username', read_only=True)
    item_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text="List of inventory item IDs to transfer"
    )
    
    class Meta:
        model = Transfer
        fields = '__all__'
        read_only_fields = ['transfer_number', 'requested_by', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        item_ids = validated_data.pop('item_ids', [])
        request = self.context.get('request')
        
        # Set the requesting user
        if request and hasattr(request, 'user'):
            validated_data['requested_by'] = request.user
        
        # Create the transfer
        transfer = Transfer.objects.create(**validated_data)
        
        # Add items to the transfer
        if item_ids:
            from_place = transfer.from_place
            items = InventoryItem.objects.filter(
                id__in=item_ids,
                current_place=from_place,
                status='available'
            )
            
            for item in items:
                TransferItem.objects.create(
                    transfer=transfer,
                    inventory_item=item
                )
        
        return transfer


class TransferCompleteSerializer(serializers.Serializer):
    """Serializer for completing a transfer"""
    transfer_id = serializers.IntegerField()
    from_signature = serializers.CharField(required=False, allow_blank=True)
    to_signature = serializers.CharField(required=False, allow_blank=True)


class StockByPlaceSerializer(serializers.Serializer):
    """Serializer for stock summary by place"""
    place_id = serializers.IntegerField()
    place_name = serializers.CharField()
    place_code = serializers.CharField()
    products = serializers.ListField()
    total_items = serializers.IntegerField()


class InventoryCodeGenerateSerializer(serializers.Serializer):
    """Serializer for generating inventory codes"""
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)
    year = serializers.IntegerField(required=False)
