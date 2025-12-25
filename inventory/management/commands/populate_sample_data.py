from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from inventory.models import Place, Category, Product, StockEntry


class Command(BaseCommand):
    help = 'Populate the database with sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting to populate sample data...'))
        
        # Create superuser if not exists
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@faculty.edu',
                password='admin123',
                first_name='Admin',
                last_name='User'
            )
            self.stdout.write(self.style.SUCCESS('✓ Created superuser (admin/admin123)'))
        
        # Create Places
        places_data = [
            {
                'name': 'Main Warehouse',
                'name_ar': 'المخزن الرئيسي',
                'code': 'MAG',
                'is_main_warehouse': True,
                'responsible_name': 'Ahmed Ben Ali',
                'responsible_title': 'Warehouse Manager',
                'description': 'Central storage facility for all incoming equipment'
            },
            {
                'name': "Dean's Office",
                'name_ar': 'مكتب العميد',
                'code': 'DEAN',
                'responsible_name': 'Dr. Fatima Mansouri',
                'responsible_title': 'Dean',
                'description': 'Administrative office of the Dean'
            },
            {
                'name': 'Computer Science HOD Office',
                'name_ar': 'مكتب رئيس قسم الإعلامية',
                'code': 'CS-HOD',
                'responsible_name': 'Dr. Mohamed Trabelsi',
                'responsible_title': 'Head of Department',
                'description': 'Computer Science department head office'
            },
            {
                'name': 'Secretary General Office',
                'name_ar': 'مكتب الأمين العام',
                'code': 'SG',
                'responsible_name': 'Mr. Karim Zouari',
                'responsible_title': 'Secretary General',
                'description': 'Secretary General administrative office'
            },
            {
                'name': 'Computer Lab 1',
                'name_ar': 'مخبر الإعلامية 1',
                'code': 'LAB1',
                'responsible_name': 'Eng. Salma Karray',
                'responsible_title': 'Lab Technician',
                'description': 'Primary computer laboratory'
            },
            {
                'name': 'Computer Lab 2',
                'name_ar': 'مخبر الإعلامية 2',
                'code': 'LAB2',
                'responsible_name': 'Eng. Rania Fourati',
                'responsible_title': 'Lab Technician',
                'description': 'Secondary computer laboratory'
            },
            {
                'name': 'Research Lab',
                'name_ar': 'مخبر البحث',
                'code': 'RES',
                'responsible_name': 'Dr. Yassine Gharbi',
                'responsible_title': 'Research Coordinator',
                'description': 'Research and development laboratory'
            }
        ]
        
        for place_data in places_data:
            place, created = Place.objects.get_or_create(
                code=place_data['code'],
                defaults=place_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created place: {place.name}'))
        
        # Create Categories
        categories_data = [
            {
                'name': 'Information Technology',
                'name_ar': 'تكنولوجيا المعلومات',
                'code': 'IT',
                'description': 'Computer hardware, peripherals, and IT equipment'
            },
            {
                'name': 'Laboratory Equipment',
                'name_ar': 'معدات المختبر',
                'code': 'LAB',
                'description': 'Scientific and laboratory equipment'
            },
            {
                'name': 'Furniture',
                'name_ar': 'الأثاث',
                'code': 'FUR',
                'description': 'Office furniture and fixtures'
            },
            {
                'name': 'Projectors',
                'name_ar': 'أجهزة العرض',
                'code': 'PRJ',
                'description': 'Projection equipment and displays'
            },
            {
                'name': 'Network Equipment',
                'name_ar': 'معدات الشبكة',
                'code': 'NET',
                'description': 'Networking hardware and infrastructure'
            }
        ]
        
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                code=cat_data['code'],
                defaults=cat_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created category: {category.name}'))
        
        # Create Products
        it_category = Category.objects.get(code='IT')
        lab_category = Category.objects.get(code='LAB')
        furniture_category = Category.objects.get(code='FUR')
        projector_category = Category.objects.get(code='PRJ')
        network_category = Category.objects.get(code='NET')
        
        products_data = [
            # IT Products
            {
                'name': 'Dell Desktop Computer',
                'name_ar': 'حاسوب مكتبي ديل',
                'category': it_category,
                'description': 'Dell OptiPlex 7090',
                'unit': 'Unit',
                'specifications': 'Intel Core i5, 8GB RAM, 256GB SSD, Windows 11 Pro'
            },
            {
                'name': 'HP Laptop',
                'name_ar': 'حاسوب محمول HP',
                'category': it_category,
                'description': 'HP EliteBook 840 G8',
                'unit': 'Unit',
                'specifications': 'Intel Core i7, 16GB RAM, 512GB SSD, Windows 11 Pro'
            },
            {
                'name': 'LED Monitor 24"',
                'name_ar': 'شاشة LED 24 بوصة',
                'category': it_category,
                'description': 'Samsung 24" Full HD Monitor',
                'unit': 'Unit',
                'specifications': '1920x1080, HDMI, DisplayPort'
            },
            {
                'name': 'Wireless Keyboard & Mouse',
                'name_ar': 'لوحة مفاتيح وفأرة لاسلكية',
                'category': it_category,
                'description': 'Logitech MK270',
                'unit': 'Set',
                'specifications': 'Wireless, USB receiver included'
            },
            {
                'name': 'Laser Printer',
                'name_ar': 'طابعة ليزر',
                'category': it_category,
                'description': 'HP LaserJet Pro',
                'unit': 'Unit',
                'specifications': 'Monochrome, Network capable, Duplex printing'
            },
            # Projectors
            {
                'name': 'LCD Projector',
                'name_ar': 'جهاز عرض LCD',
                'category': projector_category,
                'description': 'Epson EB-2250U',
                'unit': 'Unit',
                'specifications': 'WUXGA, 5000 lumens, HDMI'
            },
            {
                'name': 'Interactive Projector',
                'name_ar': 'جهاز عرض تفاعلي',
                'category': projector_category,
                'description': 'Epson BrightLink',
                'unit': 'Unit',
                'specifications': 'Touch-enabled, WXGA, 3600 lumens'
            },
            # Lab Equipment
            {
                'name': 'Oscilloscope',
                'name_ar': 'راسم الإشارة',
                'category': lab_category,
                'description': 'Digital Storage Oscilloscope',
                'unit': 'Unit',
                'specifications': '100 MHz, 2-channel, USB interface'
            },
            {
                'name': 'Multimeter',
                'name_ar': 'متعدد القياس',
                'category': lab_category,
                'description': 'Digital Multimeter',
                'unit': 'Unit',
                'specifications': 'True RMS, Auto-ranging'
            },
            # Network Equipment
            {
                'name': '24-Port Gigabit Switch',
                'name_ar': 'محول شبكة 24 منفذ',
                'category': network_category,
                'description': 'Cisco Catalyst 2960',
                'unit': 'Unit',
                'specifications': '24 x 10/100/1000, 2 x SFP'
            },
            {
                'name': 'Wireless Access Point',
                'name_ar': 'نقطة وصول لاسلكية',
                'category': network_category,
                'description': 'Ubiquiti UniFi AP',
                'unit': 'Unit',
                'specifications': 'Dual-band, 802.11ac, PoE'
            },
            # Furniture
            {
                'name': 'Office Desk',
                'name_ar': 'مكتب',
                'category': furniture_category,
                'description': 'Standard office desk',
                'unit': 'Unit',
                'specifications': '120x60cm, Wood finish'
            },
            {
                'name': 'Office Chair',
                'name_ar': 'كرسي مكتب',
                'category': furniture_category,
                'description': 'Ergonomic office chair',
                'unit': 'Unit',
                'specifications': 'Adjustable height, Lumbar support'
            },
            {
                'name': 'Filing Cabinet',
                'name_ar': 'خزانة ملفات',
                'category': furniture_category,
                'description': '4-drawer filing cabinet',
                'unit': 'Unit',
                'specifications': 'Steel, Lockable'
            }
        ]
        
        for prod_data in products_data:
            product, created = Product.objects.get_or_create(
                name=prod_data['name'],
                category=prod_data['category'],
                defaults={
                    'name_ar': prod_data['name_ar'],
                    'description': prod_data['description'],
                    'unit': prod_data['unit'],
                    'specifications': prod_data['specifications']
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created product: {product.name}'))
        
        # Create some sample stock entries
        admin_user = User.objects.get(username='admin')
        
        stock_entries_data = [
            {
                'product': Product.objects.get(name='Dell Desktop Computer'),
                'quantity': 15,
                'source': 'Dell Direct',
                'reference_number': 'PO-2025-001'
            },
            {
                'product': Product.objects.get(name='LED Monitor 24"'),
                'quantity': 30,
                'source': 'Samsung Distributor',
                'reference_number': 'PO-2025-002'
            },
            {
                'product': Product.objects.get(name='Office Chair'),
                'quantity': 20,
                'source': 'Office Furniture Ltd',
                'reference_number': 'PO-2025-003'
            },
            {
                'product': Product.objects.get(name='LCD Projector'),
                'quantity': 5,
                'source': 'Epson Tunisia',
                'reference_number': 'PO-2025-004'
            },
            {
                'product': Product.objects.get(name='Wireless Access Point'),
                'quantity': 10,
                'source': 'Network Solutions',
                'reference_number': 'PO-2025-005'
            }
        ]
        
        for entry_data in stock_entries_data:
            if not StockEntry.objects.filter(
                product=entry_data['product'],
                reference_number=entry_data['reference_number']
            ).exists():
                entry = StockEntry.objects.create(
                    **entry_data,
                    created_by=admin_user
                )
                self.stdout.write(self.style.SUCCESS(
                    f'✓ Created stock entry: {entry.quantity} x {entry.product.name}'
                ))
        
        self.stdout.write(self.style.SUCCESS('\n' + '='*50))
        self.stdout.write(self.style.SUCCESS('Sample data population complete!'))
        self.stdout.write(self.style.SUCCESS('='*50))
        self.stdout.write(self.style.WARNING('\nLogin credentials:'))
        self.stdout.write(self.style.WARNING('  Username: admin'))
        self.stdout.write(self.style.WARNING('  Password: admin123'))
        self.stdout.write(self.style.SUCCESS('\nYou can now:'))
        self.stdout.write(self.style.SUCCESS('  1. Access admin panel: http://127.0.0.1:8000/admin/'))
        self.stdout.write(self.style.SUCCESS('  2. Access dashboard: http://127.0.0.1:8000/'))
        self.stdout.write(self.style.SUCCESS('  3. Get JWT token: POST to http://127.0.0.1:8000/api/token/'))
