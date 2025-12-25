from django.db import models, transaction
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import datetime


class Place(models.Model):
    """Storage locations/places within the faculty"""
    name = models.CharField(max_length=200, unique=True)
    name_ar = models.CharField(max_length=200, blank=True, verbose_name="Arabic Name")
    code = models.CharField(max_length=50, unique=True, help_text="Short code (e.g., MAG, DEAN, LAB1)")
    description = models.TextField(blank=True)
    responsible_name = models.CharField(max_length=200, blank=True, help_text="Name of person in charge")
    responsible_title = models.CharField(max_length=200, blank=True, help_text="Title/Position")
    is_main_warehouse = models.BooleanField(default=False, help_text="Is this the main warehouse (Magasin)?")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_main_warehouse', 'name']
        verbose_name = "Place"
        verbose_name_plural = "Places"

    def __str__(self):
        return f"{self.name} ({self.code})"

    def save(self, *args, **kwargs):
        # Ensure only one main warehouse
        if self.is_main_warehouse:
            Place.objects.filter(is_main_warehouse=True).exclude(pk=self.pk).update(is_main_warehouse=False)
        super().save(*args, **kwargs)


class Category(models.Model):
    """Product categories for inventory code generation"""
    name = models.CharField(max_length=200, unique=True)
    name_ar = models.CharField(max_length=200, blank=True, verbose_name="Arabic Name")
    code = models.CharField(max_length=10, unique=True, help_text="Short code for inventory numbering (e.g., IT, LAB, PRJ)")
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return f"{self.name} ({self.code})"


class CategorySequence(models.Model):
    """Tracks the last sequence number for inventory code generation per year and category"""
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='sequences')
    year = models.IntegerField(help_text="Two-digit year (e.g., 25 for 2025)")
    last_sequence = models.IntegerField(default=0, help_text="Last used sequence number")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['category', 'year']
        ordering = ['-year', 'category']
        verbose_name = "Category Sequence"
        verbose_name_plural = "Category Sequences"

    def __str__(self):
        return f"{self.category.code}-{self.year}: {self.last_sequence}"

    @classmethod
    def get_next_sequence(cls, category, year):
        """Thread-safe method to get next sequence number"""
        with transaction.atomic():
            seq_obj, created = cls.objects.select_for_update().get_or_create(
                category=category,
                year=year,
                defaults={'last_sequence': 0}
            )
            seq_obj.last_sequence += 1
            seq_obj.save()
            return seq_obj.last_sequence


class Product(models.Model):
    """Product types/definitions (not individual items)"""
    name = models.CharField(max_length=300)
    name_ar = models.CharField(max_length=300, blank=True, verbose_name="Arabic Name")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    description = models.TextField(blank=True)
    unit = models.CharField(max_length=50, default="Unit", help_text="Unit of measurement (Unit, Box, Set, etc.)")
    specifications = models.TextField(blank=True, help_text="Technical specifications")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'name']
        verbose_name = "Product"
        verbose_name_plural = "Products"

    def __str__(self):
        return f"{self.name} ({self.category.code})"


class StockEntry(models.Model):
    """Incoming products to the main warehouse (Magasin)"""
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='entries')
    quantity = models.PositiveIntegerField()
    entry_date = models.DateField(default=timezone.now)
    source = models.CharField(max_length=300, blank=True, help_text="Supplier/Source")
    reference_number = models.CharField(max_length=200, blank=True, help_text="Purchase order or delivery note number")
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='stock_entries')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-entry_date', '-created_at']
        verbose_name = "Stock Entry"
        verbose_name_plural = "Stock Entries"

    def __str__(self):
        return f"{self.product.name} - {self.quantity} units ({self.entry_date})"

    def save(self, *args, **kwargs):
        # Auto-generate reference number if not provided
        if not self.reference_number:
            today = timezone.now().strftime('%Y%m%d')
            last_entry = StockEntry.objects.filter(
                reference_number__startswith=f"SE-{today}"
            ).order_by('-reference_number').first()
            
            if last_entry:
                last_seq = int(last_entry.reference_number.split('-')[-1])
                new_seq = last_seq + 1
            else:
                new_seq = 1
            
            self.reference_number = f"SE-{today}-{new_seq:04d}"
        
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        # Create inventory items in main warehouse without codes (codes assigned on transfer)
        if is_new:
            main_warehouse = Place.objects.filter(is_main_warehouse=True).first()
            if not main_warehouse:
                raise ValidationError("Main warehouse (Magasin) must be configured before adding stock entries.")
            
            # Create inventory items for this entry
            for _ in range(self.quantity):
                InventoryItem.objects.create(
                    product=self.product,
                    current_place=main_warehouse,
                    stock_entry=self
                )


class InventoryItem(models.Model):
    """Individual inventory items with unique codes (assigned on first transfer out of warehouse)"""
    inventory_code = models.CharField(max_length=50, unique=True, null=True, blank=True, 
                                      help_text="Unique inventory code (generated on first transfer)")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='items')
    current_place = models.ForeignKey(Place, on_delete=models.PROTECT, related_name='items')
    stock_entry = models.ForeignKey(StockEntry, on_delete=models.SET_NULL, null=True, blank=True, related_name='items')
    status = models.CharField(max_length=50, default='available', 
                             choices=[('available', 'Available'), ('in_transfer', 'In Transfer'), 
                                     ('damaged', 'Damaged'), ('retired', 'Retired')])
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Inventory Item"
        verbose_name_plural = "Inventory Items"

    def __str__(self):
        code = self.inventory_code or "No Code"
        return f"{code} - {self.product.name}"

    @staticmethod
    def generate_inventory_code(product, year=None):
        """Generate a unique inventory code for an item"""
        if year is None:
            year = datetime.now().year % 100  # Two-digit year
        
        sequence = CategorySequence.get_next_sequence(product.category, year)
        code = f"{year:02d}-{product.category.code}-{sequence:03d}"
        return code

    def assign_inventory_code(self):
        """Assign inventory code to this item (called during transfer)"""
        if not self.inventory_code:
            self.inventory_code = self.generate_inventory_code(self.product)
            self.save()
        return self.inventory_code


class Transfer(models.Model):
    """Transfer of items between places"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    transfer_number = models.CharField(max_length=100, unique=True, editable=False)
    from_place = models.ForeignKey(Place, on_delete=models.PROTECT, related_name='transfers_out')
    to_place = models.ForeignKey(Place, on_delete=models.PROTECT, related_name='transfers_in')
    transfer_date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Signatures and approval
    requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='transfers_requested')
    from_signature = models.CharField(max_length=200, blank=True, help_text="Name of person from source place")
    to_signature = models.CharField(max_length=200, blank=True, help_text="Name of person receiving at destination")
    from_signed_at = models.DateTimeField(null=True, blank=True)
    to_signed_at = models.DateTimeField(null=True, blank=True)
    
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-transfer_date', '-created_at']
        verbose_name = "Transfer"
        verbose_name_plural = "Transfers"

    def __str__(self):
        return f"Transfer {self.transfer_number}: {self.from_place.code} → {self.to_place.code}"

    def save(self, *args, **kwargs):
        if not self.transfer_number:
            # Generate transfer number: TR-YYYYMMDD-XXXX
            today = timezone.now().strftime('%Y%m%d')
            last_transfer = Transfer.objects.filter(
                transfer_number__startswith=f"TR-{today}"
            ).order_by('-transfer_number').first()
            
            if last_transfer:
                last_seq = int(last_transfer.transfer_number.split('-')[-1])
                new_seq = last_seq + 1
            else:
                new_seq = 1
            
            self.transfer_number = f"TR-{today}-{new_seq:04d}"
        
        super().save(*args, **kwargs)

    def complete_transfer(self):
        """Complete the transfer and assign inventory codes if transferring from main warehouse"""
        with transaction.atomic():
            if self.status != 'pending':
                raise ValidationError("Only pending transfers can be completed.")
            
            main_warehouse = Place.objects.filter(is_main_warehouse=True).first()
            
            # Process each transfer item
            for transfer_item in self.items.all():
                item = transfer_item.inventory_item
                
                # Assign inventory code if leaving main warehouse for the first time
                if self.from_place == main_warehouse and not item.inventory_code:
                    item.assign_inventory_code()
                
                # Update item location
                item.current_place = self.to_place
                item.save()
            
            self.status = 'completed'
            self.save()


class TransferItem(models.Model):
    """Individual items in a transfer"""
    transfer = models.ForeignKey(Transfer, on_delete=models.CASCADE, related_name='items')
    inventory_item = models.ForeignKey(InventoryItem, on_delete=models.PROTECT, related_name='transfer_history')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['transfer', 'inventory_item']
        verbose_name = "Transfer Item"
        verbose_name_plural = "Transfer Items"

    def __str__(self):
        return f"{self.transfer.transfer_number} - {self.inventory_item}"

