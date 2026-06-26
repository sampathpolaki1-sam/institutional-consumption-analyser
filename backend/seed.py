import os
import sys
from datetime import date, timedelta
from decimal import Decimal

# Add parent directory to path so we can import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database import db
from backend.models import (
    Institution, Customer, ProductCategory, Product, 
    Warehouse, StockBatch, Order, OrderItem
)
from backend.analyzer import process_consumption_for_institution_product

def seed_database(app):
    with app.app_context():
        # Clear existing tables in order
        db.session.query(OrderItem).delete()
        db.session.query(Order).delete()
        db.session.query(StockBatch).delete()
        db.session.query(Warehouse).delete()
        db.session.query(Product).delete()
        db.session.query(ProductCategory).delete()
        db.session.query(Customer).delete()
        db.session.query(Institution).delete()
        db.session.commit()

        print("Tables cleared. Seeding started...")

        # 1. Seed Product Categories
        categories = [
            ProductCategory(category_name="Cleaning Chemicals", description="Disinfectants, soap solutions, sanitizers, and detergents"),
            ProductCategory(category_name="Paper Goods & Disposables", description="Toilet paper, tissues, wipes, and paper towels"),
            ProductCategory(category_name="Cleaning Equipment", description="Mops, microfibers, vacuums, and heavy scrubbing tools"),
            ProductCategory(category_name="Personal Hygiene & Soaps", description="Liquid hand soaps, body washes, and sanitizing gels"),
            ProductCategory(category_name="Office & Institutional Stationery", description="Printers papers, registers, file folders, and writing instruments"),
            ProductCategory(category_name="Industrial Components & Bearings", description="Deep groove ball bearings, angular contact bearings, and self-aligning bearings for machinery maintenance"),
            ProductCategory(category_name="Tissue Paper Roll", description="Tissue Paper Role")
        ]
        for cat in categories:
            db.session.add(cat)
        db.session.commit()

        # Fetch categories to get IDs
        cats = {c.category_name: c.category_id for c in ProductCategory.query.all()}

        # 2. Seed Products
        products = [
            Product(category_id=cats["Cleaning Chemicals"], sku_code="SKU-FLOOR-5L", product_name="Floor Cleaner Liquid 5L", brand_name="Ganga Maxx Cleans", unit_of_measure="Canister", unit_price=Decimal("450.00"), tax=Decimal("81.00"), minimum_stock_level=50),
            Product(category_id=cats["Cleaning Chemicals"], sku_code="SKU-SANIT-5L", product_name="Hand Sanitizer Gel 5L", brand_name="Ganga Maxx Guard", unit_of_measure="Canister", unit_price=Decimal("650.00"), tax=Decimal("117.00"), minimum_stock_level=30),
            Product(category_id=cats["Paper Goods & Disposables"], sku_code="SKU-TOILET-48P", product_name="Toilet Paper Rolls (48 Pack)", brand_name="Ganga Maxx Soft", unit_of_measure="Box", unit_price=Decimal("550.00"), tax=Decimal("66.00"), minimum_stock_level=20),
            Product(category_id=cats["Personal Hygiene & Soaps"], sku_code="SKU-SOAP-5L", product_name="Premium Liquid Hand Soap 5L", brand_name="Ganga Maxx Soft", unit_of_measure="Canister", unit_price=Decimal("320.00"), tax=Decimal("57.60"), minimum_stock_level=40),
            Product(category_id=cats["Cleaning Chemicals"], sku_code="SKU-SPRAY-1L", product_name="Multipurpose Disinfectant Spray 1L", brand_name="Ganga Maxx Guard", unit_of_measure="Bottle", unit_price=Decimal("180.00"), tax=Decimal("32.40"), minimum_stock_level=100),
            Product(category_id=cats["Cleaning Equipment"], sku_code="SKU-MOP-HD", product_name="Heavy Duty Mop & Handle", brand_name="Ganga Maxx Pro", unit_of_measure="Unit", unit_price=Decimal("420.00"), tax=Decimal("75.60"), minimum_stock_level=15),
            Product(category_id=cats["Paper Goods & Disposables"], sku_code="SKU-TOWEL-20P", product_name="Paper Towels Multifold (20 Pack)", brand_name="Ganga Maxx Soft", unit_of_measure="Box", unit_price=Decimal("400.00"), tax=Decimal("48.00"), minimum_stock_level=25),
            Product(category_id=cats["Office & Institutional Stationery"], sku_code="SKU-STAT-A4COP", product_name="Copier Paper A4 Bundle (5 Reams)", brand_name="Ganga Maxx Office", unit_of_measure="Box", unit_price=Decimal("950.00"), tax=Decimal("114.00"), minimum_stock_level=30),
            Product(category_id=cats["Office & Institutional Stationery"], sku_code="SKU-STAT-FOLD", product_name="Lever Arch File Folders (10 Pack)", brand_name="Ganga Maxx Office", unit_of_measure="Box", unit_price=Decimal("600.00"), tax=Decimal("72.00"), minimum_stock_level=20),
            Product(category_id=cats["Industrial Components & Bearings"], sku_code="SKU-BEAR-DG6200", product_name="Deep Groove Ball Bearing 6200-2RS", brand_name="Ganga Maxx Industrial", unit_of_measure="Unit", unit_price=Decimal("120.00"), tax=Decimal("21.60"), minimum_stock_level=100),
            Product(category_id=cats["Industrial Components & Bearings"], sku_code="SKU-BEAR-AC7205", product_name="Angular Contact Bearing 7205-B", brand_name="Ganga Maxx Industrial", unit_of_measure="Unit", unit_price=Decimal("450.00"), tax=Decimal("81.00"), minimum_stock_level=50),
            Product(category_id=cats["Office & Institutional Stationery"], sku_code="SKU-STAT-NOTE", product_name="Executive Notebooks Spiral A5 (10 Pack)", brand_name="Ganga Maxx Office", unit_of_measure="Box", unit_price=Decimal("500.00"), tax=Decimal("60.00"), minimum_stock_level=20),
            Product(category_id=cats["Office & Institutional Stationery"], sku_code="SKU-STAT-PENS", product_name="Blue Ballpoint Pens Box (50 Pack)", brand_name="Ganga Maxx Office", unit_of_measure="Box", unit_price=Decimal("250.00"), tax=Decimal("30.00"), minimum_stock_level=40),
            Product(category_id=cats["Personal Hygiene & Soaps"], sku_code="SKU-HYG-AEROS", product_name="Lemon Fresh Air Freshener 300ml", brand_name="Ganga Maxx Fresh", unit_of_measure="Canister", unit_price=Decimal("150.00"), tax=Decimal("27.00"), minimum_stock_level=60),
            Product(category_id=cats["Paper Goods & Disposables"], sku_code="SKU-HYG-GARB", product_name="Heavy Duty Garbage Bags (Large, 100 Pack)", brand_name="Ganga Maxx Clean", unit_of_measure="Box", unit_price=Decimal("350.00"), tax=Decimal("42.00"), minimum_stock_level=50),
            Product(category_id=cats["Industrial Components & Bearings"], sku_code="SKU-BEAR-SA2208", product_name="Self-Aligning Ball Bearing 2208", brand_name="Ganga Maxx Industrial", unit_of_measure="Unit", unit_price=Decimal("650.00"), tax=Decimal("117.00"), minimum_stock_level=30),
            Product(category_id=cats["Cleaning Equipment"], sku_code="SKU-EQ-CLOTH", product_name="Microfiber Cleaning Cloths (Yellow, 10 Pack)", brand_name="Ganga Maxx Pro", unit_of_measure="Pack", unit_price=Decimal("220.00"), tax=Decimal("11.00"), minimum_stock_level=100),
            Product(category_id=cats["Cleaning Equipment"], sku_code="SKU-EQ-CLOTH-R", product_name="Microfiber Cleaning Cloths (Red, 10 Pack)", brand_name="Ganga Maxx Pro", unit_of_measure="Pack", unit_price=Decimal("220.00"), tax=Decimal("11.00"), minimum_stock_level=100),
            Product(category_id=cats["Cleaning Equipment"], sku_code="SKU-EQ-CLOTH-B", product_name="Microfiber Cleaning Cloths (Blue, 10 Pack)", brand_name="Ganga Maxx Pro", unit_of_measure="Pack", unit_price=Decimal("220.00"), tax=Decimal("11.00"), minimum_stock_level=100),
            Product(category_id=cats["Cleaning Equipment"], sku_code="SKU-EQ-BROOM", product_name="Soft Grass Broom & Dustpan Set", brand_name="Ganga Maxx Pro", unit_of_measure="Unit", unit_price=Decimal("180.00"), tax=Decimal("5.00"), minimum_stock_level=30),
            Product(category_id=cats["Tissue Paper Roll"], sku_code="SKU-TIS-PAP", product_name="Paper", brand_name="Ganga Maxx Soft", unit_of_measure="Roll", unit_price=Decimal("45.00"), tax=Decimal("2.25"), minimum_stock_level=100)
        ]
        for prod in products:
            db.session.add(prod)
        db.session.commit()

        # Fetch products to get IDs
        prods = {p.sku_code: p.product_id for p in Product.query.all()}
        prod_prices = {p.product_id: p.unit_price for p in Product.query.all()}

        # 3. Seed Warehouses
        warehouses = [
            Warehouse(warehouse_name="Central Hyderabad Warehouse", location="Hitec City, Hyderabad", manager_name="Ravi Kumar", phone="9876543210"),
            Warehouse(warehouse_name="Secunderabad Logistics Depot", location="Monda Market, Secunderabad", manager_name="Anitha Reddy", phone="9876543211")
        ]
        for wh in warehouses:
            db.session.add(wh)
        db.session.commit()

        # Fetch warehouses to get IDs
        whs = {w.warehouse_name: w.warehouse_id for w in Warehouse.query.all()}

        # 4. Seed Stock Batches
        batches = [
            StockBatch(product_id=prods["SKU-FLOOR-5L"], warehouse_id=whs["Central Hyderabad Warehouse"], batch_number="B-FLR-001", quantity_received=500, quantity_available=320, manufacturing_date=date(2026, 3, 1), expiry_date=date(2028, 3, 1)),
            StockBatch(product_id=prods["SKU-SANIT-5L"], warehouse_id=whs["Central Hyderabad Warehouse"], batch_number="B-SAN-001", quantity_received=300, quantity_available=180, manufacturing_date=date(2026, 2, 15), expiry_date=date(2028, 2, 15)),
            StockBatch(product_id=prods["SKU-TOILET-48P"], warehouse_id=whs["Secunderabad Logistics Depot"], batch_number="B-TOL-001", quantity_received=400, quantity_available=250, manufacturing_date=date(2026, 1, 10), expiry_date=date(2029, 1, 10)),
            StockBatch(product_id=prods["SKU-SOAP-5L"], warehouse_id=whs["Central Hyderabad Warehouse"], batch_number="B-SOP-001", quantity_received=600, quantity_available=450, manufacturing_date=date(2026, 4, 1), expiry_date=date(2028, 4, 1)),
            StockBatch(product_id=prods["SKU-SPRAY-1L"], warehouse_id=whs["Secunderabad Logistics Depot"], batch_number="B-SPR-001", quantity_received=1000, quantity_available=800, manufacturing_date=date(2026, 3, 15), expiry_date=date(2027, 3, 15)),
            StockBatch(product_id=prods["SKU-STAT-A4COP"], warehouse_id=whs["Central Hyderabad Warehouse"], batch_number="B-PAP-001", quantity_received=300, quantity_available=150, manufacturing_date=date(2026, 3, 1), expiry_date=date(2029, 3, 1)),
            StockBatch(product_id=prods["SKU-STAT-FOLD"], warehouse_id=whs["Central Hyderabad Warehouse"], batch_number="B-FLD-001", quantity_received=200, quantity_available=110, manufacturing_date=date(2026, 2, 1), expiry_date=date(2030, 2, 1)),
            StockBatch(product_id=prods["SKU-BEAR-DG6200"], warehouse_id=whs["Secunderabad Logistics Depot"], batch_number="B-BRG-001", quantity_received=1000, quantity_available=600, manufacturing_date=date(2026, 1, 15), expiry_date=date(2031, 1, 15)),
            StockBatch(product_id=prods["SKU-BEAR-AC7205"], warehouse_id=whs["Secunderabad Logistics Depot"], batch_number="B-BRG-002", quantity_received=500, quantity_available=350, manufacturing_date=date(2026, 1, 20), expiry_date=date(2031, 1, 20)),
            StockBatch(product_id=prods["SKU-STAT-NOTE"], warehouse_id=whs["Central Hyderabad Warehouse"], batch_number="B-NTE-001", quantity_received=250, quantity_available=180, manufacturing_date=date(2026, 3, 1), expiry_date=date(2030, 3, 1)),
            StockBatch(product_id=prods["SKU-STAT-PENS"], warehouse_id=whs["Central Hyderabad Warehouse"], batch_number="B-PEN-001", quantity_received=400, quantity_available=300, manufacturing_date=date(2026, 3, 1), expiry_date=date(2028, 3, 1)),
            StockBatch(product_id=prods["SKU-HYG-AEROS"], warehouse_id=whs["Central Hyderabad Warehouse"], batch_number="B-AER-001", quantity_received=300, quantity_available=220, manufacturing_date=date(2026, 2, 15), expiry_date=date(2028, 2, 15)),
            StockBatch(product_id=prods["SKU-HYG-GARB"], warehouse_id=whs["Secunderabad Logistics Depot"], batch_number="B-GBG-001", quantity_received=300, quantity_available=240, manufacturing_date=date(2026, 1, 10), expiry_date=date(2029, 1, 10)),
            StockBatch(product_id=prods["SKU-BEAR-SA2208"], warehouse_id=whs["Secunderabad Logistics Depot"], batch_number="B-BRG-003", quantity_received=200, quantity_available=150, manufacturing_date=date(2026, 1, 25), expiry_date=date(2031, 1, 25)),
            StockBatch(product_id=prods["SKU-EQ-CLOTH"], warehouse_id=whs["Central Hyderabad Warehouse"], batch_number="B-CLT-001", quantity_received=500, quantity_available=400, manufacturing_date=date(2026, 3, 1), expiry_date=date(2031, 3, 1)),
            StockBatch(product_id=prods["SKU-EQ-CLOTH-R"], warehouse_id=whs["Central Hyderabad Warehouse"], batch_number="B-CLT-002", quantity_received=500, quantity_available=380, manufacturing_date=date(2026, 3, 1), expiry_date=date(2031, 3, 1)),
            StockBatch(product_id=prods["SKU-EQ-CLOTH-B"], warehouse_id=whs["Central Hyderabad Warehouse"], batch_number="B-CLT-003", quantity_received=500, quantity_available=390, manufacturing_date=date(2026, 3, 1), expiry_date=date(2031, 3, 1)),
            StockBatch(product_id=prods["SKU-EQ-BROOM"], warehouse_id=whs["Secunderabad Logistics Depot"], batch_number="B-BRM-001", quantity_received=150, quantity_available=110, manufacturing_date=date(2026, 2, 1), expiry_date=date(2031, 2, 1))
        ]
        for batch in batches:
            db.session.add(batch)
        db.session.commit()

        # 5. Seed Institutions & Customers (Contacts)
        institutions = [
            Institution(institution_name="Apollo Hospitals", institution_type="Hospital", contact_person="John Manager", email="purchasing@apollohospitals.com", phone="040-23607777", address="Jubilee Hills", city="Hyderabad", state="Telangana", pincode="500033", status="ACTIVE"),
            Institution(institution_name="Hyderabad Public School", institution_type="School", contact_person="Vijay Kumar", email="admin@hpsbegumpet.org.in", phone="040-27761546", address="Begumpet", city="Hyderabad", state="Telangana", pincode="500016", status="ACTIVE"),
            Institution(institution_name="IIT Hyderabad", institution_type="College", contact_person="Dr. Prasad S.", email="facilities@iith.ac.in", phone="040-23016033", address="Kandi, Sangareddy", city="Sangareddy", state="Telangana", pincode="502285", status="ACTIVE"),
            Institution(institution_name="Novotel Hitec City", institution_type="Hotel", contact_person="Chef Housekeeping", email="housekeeping@novotelhyderabad.com", phone="040-66824444", address="Hitec City", city="Hyderabad", state="Telangana", pincode="500081", status="ACTIVE"),
            Institution(institution_name="Tech Mahindra SEZ", institution_type="Corporate Office", contact_person="Srinivas Rao", email="admin.hyd@techmahindra.com", phone="040-42426000", address="Madhapur", city="Hyderabad", state="Telangana", pincode="500081", status="ACTIVE"),
            Institution(institution_name="Bharat Heavy Electricals Ltd", institution_type="Industrial Facility", contact_person="Nageshwara Rao", email="procurement@bhel.in", phone="040-23184444", address="Ramachandrapuram", city="Hyderabad", state="Telangana", pincode="502032", status="ACTIVE"),
            Institution(institution_name="GMR Facility Management Services", institution_type="Facility Management Company", contact_person="Mohammed Ali", email="fms@gmrgroup.in", phone="040-66750000", address="Shamshabad", city="Hyderabad", state="Telangana", pincode="500409", status="ACTIVE"),
            Institution(institution_name="Premier Distributors", institution_type="Dealer", contact_person="Rajesh Agarwal", email="premierdist@gmail.com", phone="9949912345", address="Ranigunj", city="Secunderabad", state="Telangana", pincode="500003", status="ACTIVE"),
            Institution(institution_name="KIMS Hospitals", institution_type="Hospital", contact_person="Madhavi Latha", email="procurement@kimshospitals.com", phone="040-44885000", address="Secunderabad", city="Hyderabad", state="Telangana", pincode="500003", status="ACTIVE"),
            Institution(institution_name="BITS Pilani Hyderabad Campus", institution_type="College", contact_person="Dr. Rajesh Kumar", email="facilities@hyderabad.bits-pilani.ac.in", phone="040-66303999", address="Shamirpet", city="Hyderabad", state="Telangana", pincode="500078", status="ACTIVE"),
            Institution(institution_name="Wipro Manikonda Campus", institution_type="Corporate Office", contact_person="Vikram Malhotra", email="facilities.manikonda@wipro.com", phone="080-61933333", address="Manikonda", city="Hyderabad", state="Telangana", pincode="500032", status="ACTIVE"),
            Institution(institution_name="Microsoft India R&D", institution_type="Corporate Office", contact_person="Ananya Rao", email="admin.ms@microsoft.com", phone="040-30670000", address="Gachibowli", city="Hyderabad", state="Telangana", pincode="500032", status="ACTIVE"),
            Institution(institution_name="Infosys SEZ", institution_type="Corporate Office", contact_person="Vikash Singh", email="admin@infosys.com", phone="040-66420000", address="Pocharam", city="Hyderabad", state="Telangana", pincode="500088", status="ACTIVE"),
            Institution(institution_name="Osmania University", institution_type="College", contact_person="Dr. Reddy", email="facilities@osmania.ac.in", phone="040-27682444", address="Tarnaka", city="Hyderabad", state="Telangana", pincode="500007", status="ACTIVE"),
            Institution(institution_name="Care Hospitals", institution_type="Hospital", contact_person="Sita Ram", email="procurement@carehospitals.com", phone="040-30416666", address="Banjara Hills", city="Hyderabad", state="Telangana", pincode="500034", status="ACTIVE"),
            Institution(institution_name="Alphabet Inc.", institution_type="Corporate Office", contact_person="Sundar P", email="admin@alphabet.com", phone="040-12345678", address="Hitec City", city="Hyderabad", state="Telangana", pincode="500081", status="ACTIVE"),
            Institution(institution_name="Google India", institution_type="Corporate Office", contact_person="Sanjay Gupta", email="procurement@google.com", phone="040-87654321", address="Gachibowli", city="Hyderabad", state="Telangana", pincode="500032", status="ACTIVE"),
            Institution(institution_name="Amazon India", institution_type="Corporate Office", contact_person="Amit Agarwal", email="procurement@amazon.in", phone="040-99887766", address="Financial District", city="Hyderabad", state="Telangana", pincode="500032", status="ACTIVE"),
            Institution(institution_name="Meta India", institution_type="Corporate Office", contact_person="Sandhya Devanathan", email="admin@meta.in", phone="040-66554433", address="Mindspace", city="Hyderabad", state="Telangana", pincode="500081", status="ACTIVE"),
            Institution(institution_name="Apple India", institution_type="Corporate Office", contact_person="Michel", email="facilities@apple.in", phone="040-11223344", address="Gachibowli", city="Hyderabad", state="Telangana", pincode="500032", status="ACTIVE"),
            Institution(institution_name="Netflix India", institution_type="Corporate Office", contact_person="Monika", email="office@netflix.in", phone="040-55443322", address="Jubilee Hills", city="Hyderabad", state="Telangana", pincode="500033", status="ACTIVE"),
            Institution(institution_name="Samsung India", institution_type="Corporate Office", contact_person="JB Park", email="purchasing@samsung.in", phone="040-88990011", address="Madhapur", city="Hyderabad", state="Telangana", pincode="500081", status="ACTIVE")
        ]
        for inst in institutions:
            db.session.add(inst)
        db.session.commit()

        # Fetch institutions and insert matching Customers
        insts = {i.institution_name: i.institution_id for i in Institution.query.all()}
        
        customers = [
            Customer(institution_id=insts["Apollo Hospitals"], customer_name="John Manager", designation="Purchase Manager", email="john.m@apollo.com", phone="9866012345", status="ACTIVE"),
            Customer(institution_id=insts["Hyderabad Public School"], customer_name="Vijay Kumar", designation="Estate Officer", email="vijay.k@hps.com", phone="9848054321", status="ACTIVE"),
            Customer(institution_id=insts["IIT Hyderabad"], customer_name="Dr. Prasad S.", designation="Facilities Coordinator", email="prasad@iith.ac.in", phone="9440012345", status="ACTIVE"),
            Customer(institution_id=insts["Novotel Hitec City"], customer_name="Chef Housekeeping", designation="Housekeeping Director", email="hk.director@novotel.com", phone="9989012345", status="ACTIVE"),
            Customer(institution_id=insts["Tech Mahindra SEZ"], customer_name="Srinivas Rao", designation="Admin Manager", email="srinivas.r@techm.com", phone="9177012345", status="ACTIVE"),
            Customer(institution_id=insts["Bharat Heavy Electricals Ltd"], customer_name="Nageshwara Rao", designation="Procurement Officer", email="nageshwara.r@bhel.in", phone="9849012345", status="ACTIVE"),
            Customer(institution_id=insts["KIMS Hospitals"], customer_name="Madhavi Latha", designation="Procurement Lead", email="madhavi.l@kims.com", phone="9866123456", status="ACTIVE"),
            Customer(institution_id=insts["BITS Pilani Hyderabad Campus"], customer_name="Dr. Rajesh Kumar", designation="Estate Coordinator", email="rajesh.k@hyderabad.bits.in", phone="9441234567", status="ACTIVE"),
            Customer(institution_id=insts["Wipro Manikonda Campus"], customer_name="Vikram Malhotra", designation="Facilities Director", email="vikram.m@wipro.com", phone="9177123456", status="ACTIVE"),
            Customer(institution_id=insts["Microsoft India R&D"], customer_name="Ananya Rao", designation="Admin Operations Specialist", email="ananya.r@microsoft.com", phone="9989123456", status="ACTIVE"),
            Customer(institution_id=insts["Infosys SEZ"], customer_name="Vikash Singh", designation="Facilities Manager", email="vikash@infosys.com", phone="9988776655", status="ACTIVE"),
            Customer(institution_id=insts["Osmania University"], customer_name="Dr. Reddy", designation="Estate Officer", email="reddy@osmania.ac.in", phone="9988776656", status="ACTIVE"),
            Customer(institution_id=insts["Care Hospitals"], customer_name="Sita Ram", designation="Purchase Manager", email="sita@care.com", phone="9988776657", status="ACTIVE"),
            Customer(institution_id=insts["Alphabet Inc."], customer_name="Sundar P", designation="CEO", email="sundar@alphabet.com", phone="9988776658", status="ACTIVE"),
            Customer(institution_id=insts["Google India"], customer_name="Sanjay Gupta", designation="Country Manager", email="sanjay@google.com", phone="9988776659", status="ACTIVE"),
            Customer(institution_id=insts["Amazon India"], customer_name="Amit Agarwal", designation="VP India", email="amit@amazon.in", phone="9988776660", status="ACTIVE"),
            Customer(institution_id=insts["Meta India"], customer_name="Sandhya Devanathan", designation="VP Meta India", email="sandhya@meta.in", phone="9988776661", status="ACTIVE"),
            Customer(institution_id=insts["Apple India"], customer_name="Michel", designation="Operations Head", email="michel@apple.in", phone="9988776662", status="ACTIVE"),
            Customer(institution_id=insts["Netflix India"], customer_name="Monika", designation="VP Content", email="monika@netflix.in", phone="9988776663", status="ACTIVE"),
            Customer(institution_id=insts["Samsung India"], customer_name="JB Park", designation="CEO SW India", email="jbpark@samsung.in", phone="9988776664", status="ACTIVE")
        ]
        for cust in customers:
            db.session.add(cust)
        db.session.commit()

        # Fetch customers to get IDs
        custs = {c.customer_name: c.customer_id for c in Customer.query.all()}

        # 6. Seed Historical Purchase Orders spanning 6 months
        # Let's generate orders for Apollo Hospitals, Novotel, HPS, and IIT Hyderabad
        # Reference date is assumed to be 2026-06-15 (today in user metadata)
        today = date(2026, 6, 15)

        orders_data = []

        # Apollo Hospitals - Floor Cleaner (Monthly pattern, extremely stable)
        # Dates: Jan 10, Feb 09, Mar 11, Apr 10, May 10, Jun 08
        apollo_id = insts["Apollo Hospitals"]
        apollo_cust = custs["John Manager"]
        floor_id = prods["SKU-FLOOR-5L"]
        floor_price = prod_prices[floor_id]

        apollo_floor_dates = [
            today - timedelta(days=157), # Jan 10 approx
            today - timedelta(days=127), # Feb 10 approx
            today - timedelta(days=96),  # Mar 11 approx
            today - timedelta(days=66),  # Apr 10 approx
            today - timedelta(days=36),  # May 10 approx
            today - timedelta(days=7)    # Jun 08 approx
        ]
        for i, order_date in enumerate(apollo_floor_dates):
            # Qty slightly varying: 50, 52, 48, 55, 60, 65 (Increasing trend!)
            qty = [50, 52, 48, 55, 60, 65][i]
            orders_data.append({
                'inst_id': apollo_id, 'cust_id': apollo_cust, 'date': order_date,
                'items': [{'prod_id': floor_id, 'qty': qty, 'price': floor_price}],
                'remarks': f"Monthly cleaning supplies - Batch #{i+1}"
            })

        # Apollo Hospitals - Hand Sanitizer (Monthly pattern, sudden spike in June)
        san_id = prods["SKU-SANIT-5L"]
        san_price = prod_prices[san_id]
        apollo_san_dates = [
            today - timedelta(days=150),
            today - timedelta(days=120),
            today - timedelta(days=90),
            today - timedelta(days=60),
            today - timedelta(days=30),
            today - timedelta(days=5)
        ]
        for i, order_date in enumerate(apollo_san_dates):
            # Qty: 20, 22, 20, 25, 24, 50 (Huge spike at the end!)
            qty = [20, 22, 20, 25, 24, 50][i]
            orders_data.append({
                'inst_id': apollo_id, 'cust_id': apollo_cust, 'date': order_date,
                'items': [{'prod_id': san_id, 'qty': qty, 'price': san_price}],
                'remarks': f"Hand sanitizer replenishment"
            })

        # Novotel Hitec City - Liquid Soap (40 days pattern, stable)
        novotel_id = insts["Novotel Hitec City"]
        novotel_cust = custs["Chef Housekeeping"]
        soap_id = prods["SKU-SOAP-5L"]
        soap_price = prod_prices[soap_id]
        
        novotel_dates = [
            today - timedelta(days=160),
            today - timedelta(days=120),
            today - timedelta(days=80),
            today - timedelta(days=40),
            today - timedelta(days=2)
        ]
        for i, order_date in enumerate(novotel_dates):
            qty = [40, 42, 38, 45, 45][i]
            orders_data.append({
                'inst_id': novotel_id, 'cust_id': novotel_cust, 'date': order_date,
                'items': [{'prod_id': soap_id, 'qty': qty, 'price': soap_price}],
                'remarks': "Hotel soap supplies"
            })

        # Hyderabad Public School - Toilet Paper (45 days pattern)
        hps_id = insts["Hyderabad Public School"]
        hps_cust = custs["Vijay Kumar"]
        toilet_id = prods["SKU-TOILET-48P"]
        toilet_price = prod_prices[toilet_id]
        
        hps_dates = [
            today - timedelta(days=135),
            today - timedelta(days=90),
            today - timedelta(days=45),
            today - timedelta(days=5)
        ]
        for i, order_date in enumerate(hps_dates):
            qty = [20, 22, 25, 20][i]
            orders_data.append({
                'inst_id': hps_id, 'cust_id': hps_cust, 'date': order_date,
                'items': [{'prod_id': toilet_id, 'qty': qty, 'price': toilet_price}],
                'remarks': "School restroom supplies"
            })

        # IIT Hyderabad - Disinfectant Spray (Decreasing trend - Churn risk!)
        iit_id = insts["IIT Hyderabad"]
        iit_cust = custs["Dr. Prasad S."]
        spray_id = prods["SKU-SPRAY-1L"]
        spray_price = prod_prices[spray_id]

        iit_dates = [
            today - timedelta(days=140),
            today - timedelta(days=100),
            today - timedelta(days=60),
            today - timedelta(days=20)
        ]
        for i, order_date in enumerate(iit_dates):
            qty = [100, 80, 50, 20][i] # Rapidly declining purchase quantities!
            orders_data.append({
                'inst_id': iit_id, 'cust_id': iit_cust, 'date': order_date,
                'items': [{'prod_id': spray_id, 'qty': qty, 'price': spray_price}],
                'remarks': "Lab and classroom disinfectants"
            })

        # Tech Mahindra SEZ - Stationery (45-day cycle)
        techm_id = insts["Tech Mahindra SEZ"]
        techm_cust = custs["Srinivas Rao"]
        paper_id = prods["SKU-STAT-A4COP"]
        paper_price = prod_prices[paper_id]
        fold_id = prods["SKU-STAT-FOLD"]
        fold_price = prod_prices[fold_id]

        techm_dates = [
            today - timedelta(days=140),
            today - timedelta(days=95),
            today - timedelta(days=50),
            today - timedelta(days=5)
        ]
        for i, order_date in enumerate(techm_dates):
            paper_qty = [15, 16, 15, 18][i]
            fold_qty = [10, 8, 12, 15][i]
            orders_data.append({
                'inst_id': techm_id, 'cust_id': techm_cust, 'date': order_date,
                'items': [
                    {'prod_id': paper_id, 'qty': paper_qty, 'price': paper_price},
                    {'prod_id': fold_id, 'qty': fold_qty, 'price': fold_price}
                ],
                'remarks': "Monthly office stationery procurement"
            })

        # BHEL - Industrial Bearings (60-day replacement forecast)
        bhel_id = insts["Bharat Heavy Electricals Ltd"]
        bhel_cust = custs["Nageshwara Rao"]
        dg_bearing_id = prods["SKU-BEAR-DG6200"]
        dg_bearing_price = prod_prices[dg_bearing_id]
        ac_bearing_id = prods["SKU-BEAR-AC7205"]
        ac_bearing_price = prod_prices[ac_bearing_id]

        bhel_dates = [
            today - timedelta(days=130),
            today - timedelta(days=70),
            today - timedelta(days=10)
        ]
        for i, order_date in enumerate(bhel_dates):
            dg_qty = [100, 120, 110][i]
            ac_qty = [30, 25, 35][i]
            orders_data.append({
                'inst_id': bhel_id, 'cust_id': bhel_cust, 'date': order_date,
                'items': [
                    {'prod_id': dg_bearing_id, 'qty': dg_qty, 'price': dg_bearing_price},
                    {'prod_id': ac_bearing_id, 'qty': ac_qty, 'price': ac_bearing_price}
                ],
                'remarks': "Scheduled factory machinery bearings replacement"
            })

        # KIMS Hospitals - Hygiene (30-day stable cycle)
        kims_id = insts["KIMS Hospitals"]
        kims_cust = custs["Madhavi Latha"]
        floor_id = prods["SKU-FLOOR-5L"]
        floor_price = prod_prices[floor_id]
        soap_id = prods["SKU-SOAP-5L"]
        soap_price = prod_prices[soap_id]
        aeros_id = prods["SKU-HYG-AEROS"]
        aeros_price = prod_prices[aeros_id]
        cloth_r_id = prods["SKU-EQ-CLOTH-R"]
        cloth_r_price = prod_prices[cloth_r_id]

        kims_dates = [
            today - timedelta(days=120),
            today - timedelta(days=90),
            today - timedelta(days=60),
            today - timedelta(days=30),
            today - timedelta(days=5)
        ]
        for i, order_date in enumerate(kims_dates):
            orders_data.append({
                'inst_id': kims_id, 'cust_id': kims_cust, 'date': order_date,
                'items': [
                    {'prod_id': floor_id, 'qty': 40, 'price': floor_price},
                    {'prod_id': soap_id, 'qty': 20, 'price': soap_price},
                    {'prod_id': aeros_id, 'qty': 15, 'price': aeros_price},
                    {'prod_id': cloth_r_id, 'qty': 5, 'price': cloth_r_price}
                ],
                'remarks': "Monthly sanitation and washroom accessory procurement"
            })

        # BITS Pilani Hyderabad Campus - Stationery & Hygiene (45-day stable cycle)
        bits_id = insts["BITS Pilani Hyderabad Campus"]
        bits_cust = custs["Dr. Rajesh Kumar"]
        paper_id = prods["SKU-STAT-A4COP"]
        paper_price = prod_prices[paper_id]
        pens_id = prods["SKU-STAT-PENS"]
        pens_price = prod_prices[pens_id]
        bag_id = prods["SKU-HYG-GARB"]
        bag_price = prod_prices[bag_id]

        bits_dates = [
            today - timedelta(days=135),
            today - timedelta(days=90),
            today - timedelta(days=45),
            today - timedelta(days=2)
        ]
        for i, order_date in enumerate(bits_dates):
            orders_data.append({
                'inst_id': bits_id, 'cust_id': bits_cust, 'date': order_date,
                'items': [
                    {'prod_id': paper_id, 'qty': 25, 'price': paper_price},
                    {'prod_id': pens_id, 'qty': 5, 'price': pens_price},
                    {'prod_id': bag_id, 'qty': 10, 'price': bag_price}
                ],
                'remarks': "Bi-monthly educational stationery and waste bag replenishment"
            })

        # Wipro Manikonda Campus - Corporate Office (30-day stable cycle)
        wipro_id = insts["Wipro Manikonda Campus"]
        wipro_cust = custs["Vikram Malhotra"]
        note_id = prods["SKU-STAT-NOTE"]
        note_price = prod_prices[note_id]
        pens_id = prods["SKU-STAT-PENS"]
        pens_price = prod_prices[pens_id]
        aeros_id = prods["SKU-HYG-AEROS"]
        aeros_price = prod_prices[aeros_id]
        tissue_id = prods["SKU-TIS-PAP"]
        tissue_price = prod_prices[tissue_id]
        mop_id = prods["SKU-MOP-HD"]
        mop_price = prod_prices[mop_id]

        wipro_dates = [
            today - timedelta(days=90),
            today - timedelta(days=60),
            today - timedelta(days=30),
            today - timedelta(days=8)
        ]
        for i, order_date in enumerate(wipro_dates):
            orders_data.append({
                'inst_id': wipro_id, 'cust_id': wipro_cust, 'date': order_date,
                'items': [
                    {'prod_id': soap_id, 'qty': 20, 'price': soap_price},
                    {'prod_id': aeros_id, 'qty': 10, 'price': aeros_price},
                    {'prod_id': paper_id, 'qty': 30, 'price': paper_price}
                ],
                'remarks': "Bi-monthly hygiene & stationery restock"
            })
            
        # Apple India
        apple_id = insts["Apple India"]
        apple_cust = custs["Michel"]
        
        apple_dates = [
            today - timedelta(days=120),
            today - timedelta(days=60),
            today - timedelta(days=5)
        ]
        for i, order_date in enumerate(apple_dates):
            orders_data.append({
                'inst_id': apple_id, 'cust_id': apple_cust, 'date': order_date,
                'items': [
                    {'prod_id': paper_id, 'qty': 100, 'price': paper_price},
                    {'prod_id': tissue_id, 'qty': 200, 'price': tissue_price}
                ],
                'remarks': "Quarterly restock"
            })
            
        # Netflix India
        netflix_id = insts["Netflix India"]
        netflix_cust = custs["Monika"]
        netflix_dates = [today - timedelta(days=15)]
        for i, order_date in enumerate(netflix_dates):
            orders_data.append({
                'inst_id': netflix_id, 'cust_id': netflix_cust, 'date': order_date,
                'items': [
                    {'prod_id': soap_id, 'qty': 30, 'price': soap_price},
                    {'prod_id': mop_id, 'qty': 5, 'price': mop_price}
                ],
                'remarks': "Initial setup stock"
            })
            
        # Samsung India
        samsung_id = insts["Samsung India"]
        samsung_cust = custs["JB Park"]
        samsung_dates = [today - timedelta(days=20), today - timedelta(days=2)]
        for i, order_date in enumerate(samsung_dates):
            orders_data.append({
                'inst_id': samsung_id, 'cust_id': samsung_cust, 'date': order_date,
                'items': [
                    {'prod_id': pens_id, 'qty': 100, 'price': pens_price},
                    {'prod_id': fold_id, 'qty': 50, 'price': fold_price}
                ],
                'remarks': "Hardware lab stationery"
            })
            
        # Amazon India - Stationery & Cleaning (High volume)
        amazon_id = insts["Amazon India"]
        amazon_cust = custs["Amit Agarwal"]
        
        amazon_dates = [
            today - timedelta(days=100),
            today - timedelta(days=70),
            today - timedelta(days=40),
            today - timedelta(days=10)
        ]
        for i, order_date in enumerate(amazon_dates):
            orders_data.append({
                'inst_id': amazon_id, 'cust_id': amazon_cust, 'date': order_date,
                'items': [
                    {'prod_id': paper_id, 'qty': [100, 110, 95, 105][i], 'price': paper_price},
                    {'prod_id': tissue_id, 'qty': [200, 210, 190, 220][i], 'price': tissue_price},
                    {'prod_id': mop_id, 'qty': [10, 5, 12, 8][i], 'price': mop_price}
                ],
                'remarks': "Monthly campus bulk supplies"
            })
            
        # Meta India - Office Supplies
        meta_id = insts["Meta India"]
        meta_cust = custs["Sandhya Devanathan"]
        
        meta_dates = [
            today - timedelta(days=80),
            today - timedelta(days=45),
            today - timedelta(days=15)
        ]
        for i, order_date in enumerate(meta_dates):
            orders_data.append({
                'inst_id': meta_id, 'cust_id': meta_cust, 'date': order_date,
                'items': [
                    {'prod_id': pens_id, 'qty': [50, 40, 60][i], 'price': pens_price},
                    {'prod_id': fold_id, 'qty': [30, 20, 25][i], 'price': fold_price},
                    {'prod_id': paper_id, 'qty': [40, 45, 50][i], 'price': paper_price}
                ],
                'remarks': "Regular stationery restocking"
            })

        # Microsoft India R&D - Office stationery (40-day cycle)
        ms_id = insts["Microsoft India R&D"]
        ms_cust = custs["Ananya Rao"]
        paper_id = prods["SKU-STAT-A4COP"]
        paper_price = prod_prices[paper_id]
        fold_id = prods["SKU-STAT-FOLD"]
        fold_price = prod_prices[fold_id]
        cloth_b_id = prods["SKU-EQ-CLOTH-B"]
        cloth_b_price = prod_prices[cloth_b_id]

        ms_dates = [
            today - timedelta(days=125),
            today - timedelta(days=85),
            today - timedelta(days=45),
            today - timedelta(days=5)
        ]
        for i, order_date in enumerate(ms_dates):
            orders_data.append({
                'inst_id': ms_id, 'cust_id': ms_cust, 'date': order_date,
                'items': [
                    {'prod_id': paper_id, 'qty': 30, 'price': paper_price},
                    {'prod_id': fold_id, 'qty': 15, 'price': fold_price},
                    {'prod_id': cloth_b_id, 'qty': 8, 'price': cloth_b_price}
                ],
                'remarks': "Corporate R&D workspace administration procurement"
            })

        # Infosys SEZ - Stationery
        infosys_id = insts["Infosys SEZ"]
        infosys_cust = custs["Vikash Singh"]
        paper_id = prods["SKU-STAT-A4COP"]
        paper_price = prod_prices[paper_id]

        infosys_dates = [
            today - timedelta(days=60),
            today - timedelta(days=30),
            today - timedelta(days=5)
        ]
        for i, order_date in enumerate(infosys_dates):
            orders_data.append({
                'inst_id': infosys_id, 'cust_id': infosys_cust, 'date': order_date,
                'items': [
                    {'prod_id': paper_id, 'qty': 40, 'price': paper_price}
                ],
                'remarks': "Monthly paper replenishment"
            })

        # Process and write these orders to database
        for o_data in orders_data:
            tot_amount = 0
            for item in o_data['items']:
                p_tax = Product.query.get(item['prod_id']).tax or 0
                tot_amount += item['qty'] * (item['price'] + p_tax)
            
            new_order = Order(
                institution_id=o_data['inst_id'],
                customer_id=o_data['cust_id'],
                order_date=o_data['date'],
                total_amount=tot_amount,
                order_status='DELIVERED',
                remarks=o_data['remarks']
            )
            db.session.add(new_order)
            db.session.commit()

            # Create Order Items
            for item in o_data['items']:
                new_item = OrderItem(
                    order_id=new_order.order_id,
                    product_id=item['prod_id'],
                    quantity=item['qty'],
                    unit_price=item['price'],
                    line_total=item['qty'] * (item['price'] + (Product.query.get(item['prod_id']).tax or 0))
                )
                db.session.add(new_item)
            db.session.commit()

        print(f"Created {len(orders_data)} orders with items successfully.")

        # 7. Run Analytics calculation for seeded histories to generate initial patterns and reorders!
        print("Running initial consumption analysis engine...")
        for inst_name, inst_id in insts.items():
            for sku, prod_id in prods.items():
                process_consumption_for_institution_product(inst_id, prod_id, current_date=today)

        print("Database seeding completed successfully!")
