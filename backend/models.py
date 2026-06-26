from datetime import datetime
from backend.database import db

class Institution(db.Model):
    __tablename__ = 'institutions'
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    
    institution_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    institution_name = db.Column(db.String(255), nullable=False)
    institution_type = db.Column(db.String(100))
    contact_person = db.Column(db.String(150))
    email = db.Column(db.String(150))
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    pincode = db.Column(db.String(20))
    status = db.Column(db.String(50), default='ACTIVE')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    customers = db.relationship('Customer', backref='institution', cascade='all, delete-orphan')
    orders = db.relationship('Order', backref='institution', lazy=True)
    consumption_patterns = db.relationship('ConsumptionPattern', backref='institution', lazy=True)
    reorder_predictions = db.relationship('ReorderPrediction', backref='institution', lazy=True)
    sales_alerts = db.relationship('SalesAlert', backref='institution', lazy=True)
    ai_insights = db.relationship('AIInsight', backref='institution', lazy=True)

    def to_dict(self):
        return {
            'institution_id': self.institution_id,
            'institution_name': self.institution_name,
            'institution_type': self.institution_type,
            'contact_person': self.contact_person,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'city': self.city,
            'state': self.state,
            'pincode': self.pincode,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Customer(db.Model):
    __tablename__ = 'customers'
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    
    customer_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    institution_id = db.Column(db.BigInteger, db.ForeignKey('institutions.institution_id', ondelete='CASCADE'), nullable=False)
    customer_name = db.Column(db.String(150), nullable=False)
    designation = db.Column(db.String(100))
    email = db.Column(db.String(150))
    phone = db.Column(db.String(20))
    status = db.Column(db.String(50), default='ACTIVE')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    orders = db.relationship('Order', backref='customer', lazy=True)

    def to_dict(self):
        return {
            'customer_id': self.customer_id,
            'institution_id': self.institution_id,
            'institution_name': self.institution.institution_name if self.institution else None,
            'customer_name': self.customer_name,
            'designation': self.designation,
            'email': self.email,
            'phone': self.phone,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class ProductCategory(db.Model):
    __tablename__ = 'product_categories'
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    
    category_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    category_name = db.Column(db.String(150), nullable=False, unique=True)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    products = db.relationship('Product', backref='category', lazy=True)

    def to_dict(self):
        return {
            'category_id': self.category_id,
            'category_name': self.category_name,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Product(db.Model):
    __tablename__ = 'products'
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    
    product_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    category_id = db.Column(db.BigInteger, db.ForeignKey('product_categories.category_id'), nullable=False)
    sku_code = db.Column(db.String(100), nullable=False, unique=True)
    product_name = db.Column(db.String(255), nullable=False)
    brand_name = db.Column(db.String(150))
    unit_of_measure = db.Column(db.String(50))
    unit_price = db.Column(db.Numeric(12, 2))
    tax = db.Column(db.Numeric(12, 2), default=0.0)
    minimum_stock_level = db.Column(db.Integer, default=0)
    status = db.Column(db.String(50), default='ACTIVE')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    order_items = db.relationship('OrderItem', backref='product', lazy=True)
    stock_batches = db.relationship('StockBatch', backref='product', lazy=True)
    consumption_patterns = db.relationship('ConsumptionPattern', backref='product', lazy=True)
    reorder_predictions = db.relationship('ReorderPrediction', backref='product', lazy=True)
    sales_alerts = db.relationship('SalesAlert', backref='product', lazy=True)

    def to_dict(self):
        return {
            'product_id': self.product_id,
            'category_id': self.category_id,
            'category_name': self.category.category_name if self.category else None,
            'sku_code': self.sku_code,
            'product_name': self.product_name,
            'brand_name': self.brand_name,
            'unit_of_measure': self.unit_of_measure,
            'unit_price': float(self.unit_price) if self.unit_price else 0.0,
            'tax': float(self.tax) if self.tax else 0.0,
            'minimum_stock_level': self.minimum_stock_level,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Warehouse(db.Model):
    __tablename__ = 'warehouses'
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    
    warehouse_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    warehouse_name = db.Column(db.String(255), nullable=False)
    location = db.Column(db.Text)
    manager_name = db.Column(db.String(150))
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    stock_batches = db.relationship('StockBatch', backref='warehouse', lazy=True)

    def to_dict(self):
        return {
            'warehouse_id': self.warehouse_id,
            'warehouse_name': self.warehouse_name,
            'location': self.location,
            'manager_name': self.manager_name,
            'phone': self.phone,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class StockBatch(db.Model):
    __tablename__ = 'stock_batches'
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    
    batch_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    product_id = db.Column(db.BigInteger, db.ForeignKey('products.product_id'), nullable=False)
    warehouse_id = db.Column(db.BigInteger, db.ForeignKey('warehouses.warehouse_id'), nullable=False)
    batch_number = db.Column(db.String(100), nullable=False, unique=True)
    quantity_received = db.Column(db.Integer, nullable=False)
    quantity_available = db.Column(db.Integer, nullable=False)
    manufacturing_date = db.Column(db.Date)
    expiry_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'batch_id': self.batch_id,
            'product_id': self.product_id,
            'warehouse_id': self.warehouse_id,
            'batch_number': self.batch_number,
            'quantity_received': self.quantity_received,
            'quantity_available': self.quantity_available,
            'manufacturing_date': self.manufacturing_date.isoformat() if self.manufacturing_date else None,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Order(db.Model):
    __tablename__ = 'orders'
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    
    order_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    institution_id = db.Column(db.BigInteger, db.ForeignKey('institutions.institution_id'), nullable=False)
    customer_id = db.Column(db.BigInteger, db.ForeignKey('customers.customer_id'), nullable=True)
    order_date = db.Column(db.Date, nullable=False)
    total_amount = db.Column(db.Numeric(14, 2), default=0.0)
    order_status = db.Column(db.String(50), default='PLACED')
    remarks = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    items = db.relationship('OrderItem', backref='order', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'order_id': self.order_id,
            'institution_id': self.institution_id,
            'institution_name': self.institution.institution_name if self.institution else None,
            'customer_id': self.customer_id,
            'customer_name': self.customer.customer_name if self.customer else None,
            'order_date': self.order_date.isoformat() if self.order_date else None,
            'total_amount': float(self.total_amount) if self.total_amount else 0.0,
            'order_status': self.order_status,
            'remarks': self.remarks,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    
    order_item_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_id = db.Column(db.BigInteger, db.ForeignKey('orders.order_id', ondelete='CASCADE'), nullable=False)
    product_id = db.Column(db.BigInteger, db.ForeignKey('products.product_id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Numeric(12, 2), nullable=False)
    tax = db.Column(db.Numeric(12, 2), default=0.0)
    line_total = db.Column(db.Numeric(14, 2), nullable=False)

    def to_dict(self):
        return {
            'order_item_id': self.order_item_id,
            'order_id': self.order_id,
            'product_id': self.product_id,
            'product_name': self.product.product_name if self.product else None,
            'sku_code': self.product.sku_code if self.product else None,
            'quantity': self.quantity,
            'unit_price': float(self.unit_price) if self.unit_price else 0.0,
            'tax': float(self.tax) if self.tax else 0.0,
            'line_total': float(self.line_total) if self.line_total else 0.0
        }

class ConsumptionPattern(db.Model):
    __tablename__ = 'consumption_patterns'
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    
    pattern_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    institution_id = db.Column(db.BigInteger, db.ForeignKey('institutions.institution_id'), nullable=False)
    product_id = db.Column(db.BigInteger, db.ForeignKey('products.product_id'), nullable=False)
    consumption_month = db.Column(db.Integer, nullable=False) # 1-12
    consumption_year = db.Column(db.Integer, nullable=False)
    total_quantity_consumed = db.Column(db.Numeric(12, 2))
    average_daily_usage = db.Column(db.Numeric(12, 2))
    usage_trend = db.Column(db.String(50)) # INCREASING, DECREASING, STABLE
    seasonal_spike = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'pattern_id': self.pattern_id,
            'institution_id': self.institution_id,
            'institution_name': self.institution.institution_name if self.institution else None,
            'product_id': self.product_id,
            'product_name': self.product.product_name if self.product else None,
            'consumption_month': self.consumption_month,
            'consumption_year': self.consumption_year,
            'total_quantity_consumed': float(self.total_quantity_consumed) if self.total_quantity_consumed else 0.0,
            'average_daily_usage': float(self.average_daily_usage) if self.average_daily_usage else 0.0,
            'usage_trend': self.usage_trend,
            'seasonal_spike': self.seasonal_spike,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class ReorderPrediction(db.Model):
    __tablename__ = 'reorder_predictions'
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    
    prediction_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    institution_id = db.Column(db.BigInteger, db.ForeignKey('institutions.institution_id'), nullable=False)
    product_id = db.Column(db.BigInteger, db.ForeignKey('products.product_id'), nullable=False)
    predicted_reorder_date = db.Column(db.Date)
    days_until_reorder = db.Column(db.Integer)
    confidence_score = db.Column(db.Numeric(5, 2))
    risk_level = db.Column(db.String(50)) # HIGH, MEDIUM, LOW
    recommendation = db.Column(db.Text)
    prediction_status = db.Column(db.String(50), default='PENDING') # PENDING, FULFILLED
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'prediction_id': self.prediction_id,
            'institution_id': self.institution_id,
            'institution_name': self.institution.institution_name if self.institution else None,
            'product_id': self.product_id,
            'product_name': self.product.product_name if self.product else None,
            'predicted_reorder_date': self.predicted_reorder_date.isoformat() if self.predicted_reorder_date else None,
            'days_until_reorder': self.days_until_reorder,
            'confidence_score': float(self.confidence_score) if self.confidence_score else 0.0,
            'risk_level': self.risk_level,
            'recommendation': self.recommendation,
            'prediction_status': self.prediction_status,
            'generated_at': self.generated_at.isoformat() if self.generated_at else None
        }

class SalesAlert(db.Model):
    __tablename__ = 'sales_alerts'
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    
    alert_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    institution_id = db.Column(db.BigInteger, db.ForeignKey('institutions.institution_id'), nullable=False)
    product_id = db.Column(db.BigInteger, db.ForeignKey('products.product_id'), nullable=True)
    alert_type = db.Column(db.String(100)) # REORDER, RISK, SYSTEM
    alert_message = db.Column(db.Text)
    priority_level = db.Column(db.String(50)) # HIGH, MEDIUM, LOW
    alert_status = db.Column(db.String(50), default='OPEN') # OPEN, RESOLVED
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'alert_id': self.alert_id,
            'institution_id': self.institution_id,
            'institution_name': self.institution.institution_name if self.institution else None,
            'product_id': self.product_id,
            'product_name': self.product.product_name if self.product else None,
            'alert_type': self.alert_type,
            'alert_message': self.alert_message,
            'priority_level': self.priority_level,
            'alert_status': self.alert_status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class AIInsight(db.Model):
    __tablename__ = 'ai_insights'
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    
    insight_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    institution_id = db.Column(db.BigInteger, db.ForeignKey('institutions.institution_id'), nullable=False)
    insight_title = db.Column(db.String(255))
    insight_text = db.Column(db.Text)
    generated_by = db.Column(db.String(50), default='RULE_ENGINE')
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'insight_id': self.insight_id,
            'institution_id': self.institution_id,
            'institution_name': self.institution.institution_name if self.institution else None,
            'insight_title': self.insight_title,
            'insight_text': self.insight_text,
            'generated_by': self.generated_by,
            'generated_at': self.generated_at.isoformat() if self.generated_at else None
        }
