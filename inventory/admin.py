from django.contrib import admin
from .models import Place, Category, CategorySequence, Product, StockEntry, InventoryItem, Transfer, TransferItem


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'responsible_name', 'is_main_warehouse', 'created_at']
    list_filter = ['is_main_warehouse', 'created_at']
    search_fields = ['name', 'code', 'responsible_name']
    ordering = ['-is_main_warehouse', 'name']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'created_at']
    search_fields = ['name', 'code']
    ordering = ['name']


@admin.register(CategorySequence)
class CategorySequenceAdmin(admin.ModelAdmin):
    list_display = ['category', 'year', 'last_sequence', 'updated_at']
    list_filter = ['year', 'category']
    ordering = ['-year', 'category']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'unit', 'created_at']
    list_filter = ['category', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['category', 'name']


@admin.register(StockEntry)
class StockEntryAdmin(admin.ModelAdmin):
    list_display = ['product', 'quantity', 'entry_date', 'source', 'created_by', 'created_at']
    list_filter = ['entry_date', 'product__category', 'created_at']
    search_fields = ['product__name', 'source', 'reference_number']
    ordering = ['-entry_date', '-created_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ['inventory_code', 'product', 'current_place', 'status', 'created_at']
    list_filter = ['current_place', 'status', 'product__category', 'created_at']
    search_fields = ['inventory_code', 'product__name']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']


class TransferItemInline(admin.TabularInline):
    model = TransferItem
    extra = 0
    readonly_fields = ['created_at']


@admin.register(Transfer)
class TransferAdmin(admin.ModelAdmin):
    list_display = ['transfer_number', 'from_place', 'to_place', 'transfer_date', 'status', 'requested_by']
    list_filter = ['status', 'transfer_date', 'from_place', 'to_place', 'created_at']
    search_fields = ['transfer_number', 'notes']
    ordering = ['-transfer_date', '-created_at']
    readonly_fields = ['transfer_number', 'created_at', 'updated_at']
    inlines = [TransferItemInline]
    
    fieldsets = (
        ('Transfer Information', {
            'fields': ('transfer_number', 'from_place', 'to_place', 'transfer_date', 'status')
        }),
        ('Signatures', {
            'fields': ('requested_by', 'from_signature', 'to_signature', 'from_signed_at', 'to_signed_at')
        }),
        ('Additional Info', {
            'fields': ('notes', 'created_at', 'updated_at')
        }),
    )


@admin.register(TransferItem)
class TransferItemAdmin(admin.ModelAdmin):
    list_display = ['transfer', 'inventory_item', 'created_at']
    list_filter = ['transfer__status', 'created_at']
    search_fields = ['transfer__transfer_number', 'inventory_item__inventory_code']
    ordering = ['-created_at']

