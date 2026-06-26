import os
import unittest
import json
from datetime import date, timedelta
from decimal import Decimal

# Add parent directory to path so we can import modules
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import app
from backend.database import db
from backend.models import (
    Institution, ProductCategory, Product, Order, 
    OrderItem, ReorderPrediction, SalesAlert, Customer
)

class InstitutionalAnalyzerTestCase(unittest.TestCase):
    def setUp(self):
        # Configure app for testing
        app.config['TESTING'] = True
        # Use an in-memory SQLite database for testing
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        self.client = app.test_client()
        
        # Initialize and create all tables
        self.app_context = app.app_context()
        self.app_context.push()
        db.create_all()
        
        # Seed basic metadata needed for tests
        self.seed_test_data()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def seed_test_data(self):
        # 1. Create Institution
        self.inst = Institution(
            institution_name="Test General Hospital",
            institution_type="Hospital",
            contact_person="Dr. Alice Smith",
            email="alice@testhospital.org",
            status="ACTIVE"
        )
        db.session.add(self.inst)
        db.session.commit()

        # Create contact customer
        self.cust = Customer(
            institution_id=self.inst.institution_id,
            customer_name="Dr. Alice Smith",
            designation="Chief Surgeon",
            status="ACTIVE"
        )
        db.session.add(self.cust)
        db.session.commit()

        # 2. Create Category
        self.cat = ProductCategory(
            category_name="Sanitization",
            description="Sanitizers and hand washes"
        )
        db.session.add(self.cat)
        db.session.commit()

        # 3. Create Product
        self.prod = Product(
            category_id=self.cat.category_id,
            sku_code="SKU-TEST-SAN",
            product_name="Test Sanitizer 1L",
            brand_name="Test Brand",
            unit_price=Decimal("150.00"),
            status="ACTIVE"
        )
        db.session.add(self.prod)
        db.session.commit()

    def test_order_creation_validation(self):
        # Missing institution_id
        payload = {
            "order_date": "2026-06-15",
            "items": [{"product_id": self.prod.product_id, "quantity": 10, "unit_price": 150.00}]
        }
        res = self.client.post('/api/orders', json=payload)
        self.assertEqual(res.status_code, 422)
        data = json.loads(res.data)
        self.assertFalse(data['success'])
        self.assertIn("Institution ID is required", data['errors'])

    def test_order_creation_success(self):
        payload = {
            "institution_id": self.inst.institution_id,
            "customer_id": self.cust.customer_id,
            "order_date": "2026-06-15",
            "remarks": "Urgent order",
            "items": [
                {
                    "product_id": self.prod.product_id,
                    "quantity": 12,
                    "unit_price": 150.00
                }
            ]
        }
        res = self.client.post('/api/orders', json=payload)
        self.assertEqual(res.status_code, 201)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        self.assertEqual(data['data']['total_amount'], 1800.0)

        # Confirm DB storage
        order = Order.query.get(data['data']['order_id'])
        self.assertIsNotNone(order)
        self.assertEqual(order.total_amount, Decimal('1800.00'))
        self.assertEqual(len(order.items), 1)
        self.assertEqual(order.items[0].quantity, 12)

    def test_consumption_analysis_calculation(self):
        # Seed multiple orders to test the multiple-orders interval logic
        order_dates = [
            date(2026, 3, 1),
            date(2026, 4, 1),
            date(2026, 5, 1),
            date(2026, 6, 1)
        ]
        # Intervals are 31 days, 30 days, 31 days (Average interval = 30.66 days)
        # Quantities: 30, 30, 30, 30
        
        for o_date in order_dates:
            new_order = Order(
                institution_id=self.inst.institution_id,
                customer_id=self.cust.customer_id,
                order_date=o_date,
                total_amount=Decimal('4500.00'),
                order_status='DELIVERED'
            )
            db.session.add(new_order)
            db.session.commit()

            item = OrderItem(
                order_id=new_order.order_id,
                product_id=self.prod.product_id,
                quantity=30,
                unit_price=Decimal('150.00'),
                line_total=Decimal('4500.00')
            )
            db.session.add(item)
            db.session.commit()

        # Run process consumption manually
        payload = {
            "institution_id": self.inst.institution_id,
            "product_id": self.prod.product_id,
            "current_date": "2026-06-01" # Set relative to last order
        }
        res = self.client.post('/api/process-consumption', json=payload)
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])

        analysis = data['data']
        self.assertEqual(analysis['usage_trend'], 'STABLE')
        # Average daily usage = (30+30+30) / (92 days total interval) = 0.978 units/day
        self.assertAlmostEqual(analysis['average_usage'], 0.978 * 30, delta=1.5)
        self.assertIsNotNone(analysis['predicted_reorder_date'])
        self.assertIn("inventory", analysis['recommendation'])

        # Check that prediction and alerts are stored in DB
        pred = ReorderPrediction.query.filter_by(
            institution_id=self.inst.institution_id,
            product_id=self.prod.product_id
        ).first()
        self.assertIsNotNone(pred)
        self.assertEqual(pred.risk_level, 'LOW') # 30 units at 0.978 units/day lasts ~30 days, so plenty of time remaining

    def test_dashboard_analytics_api(self):
        # Seed an order
        order = Order(
            institution_id=self.inst.institution_id,
            customer_id=self.cust.customer_id,
            order_date=date(2026, 6, 15),
            total_amount=Decimal('3000.00'),
            order_status='PLACED'
        )
        db.session.add(order)
        db.session.commit()

        item = OrderItem(
            order_id=order.order_id,
            product_id=self.prod.product_id,
            quantity=20,
            unit_price=Decimal('150.00'),
            line_total=Decimal('3000.00')
        )
        db.session.add(item)
        db.session.commit()

        res = self.client.get('/api/dashboard')
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)['data']
        self.assertEqual(data['total_institutions'], 1)
        self.assertEqual(data['active_customers'], 1)
        self.assertEqual(data['monthly_orders'], 1)
        self.assertEqual(data['consumption_summary']['Sanitization'], 20)

    def test_process_consumption_readonly_fallback(self):
        from unittest.mock import patch
        
        # Seed an order to have analysis data
        new_order = Order(
            institution_id=self.inst.institution_id,
            customer_id=self.cust.customer_id,
            order_date=date(2026, 6, 1),
            total_amount=Decimal('1500.00'),
            order_status='DELIVERED'
        )
        db.session.add(new_order)
        db.session.commit()

        item = OrderItem(
            order_id=new_order.order_id,
            product_id=self.prod.product_id,
            quantity=10,
            unit_price=Decimal('150.00'),
            line_total=Decimal('1500.00')
        )
        db.session.add(item)
        db.session.commit()

        # Mock db.session.commit to raise an OperationalError (simulating read-only DB)
        from sqlalchemy.exc import OperationalError
        with patch('backend.database.db.session.commit', side_effect=OperationalError("statement", {}, "attempt to write a readonly database")):
            payload = {
                "institution_id": self.inst.institution_id,
                "product_id": self.prod.product_id,
                "current_date": "2026-06-01"
            }
            res = self.client.post('/api/process-consumption', json=payload)
            
            # The endpoint should still return HTTP 200 Success even if DB commit fails!
            self.assertEqual(res.status_code, 200)
            data = json.loads(res.data)
            self.assertTrue(data['success'])
            self.assertEqual(data['data']['risk_level'], 'MEDIUM')
            self.assertIn("Only one purchase order recorded", data['data']['recommendation'])

if __name__ == '__main__':
    unittest.main()
