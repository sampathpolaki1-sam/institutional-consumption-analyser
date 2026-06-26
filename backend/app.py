import os
from datetime import datetime, date
from decimal import Decimal
from flask import Flask, request, jsonify
from flask_cors import CORS
from backend.config import Config
from backend.database import db, init_db
from backend.models import (
    Institution, Customer, ProductCategory, Product, 
    Warehouse, StockBatch, Order, OrderItem, 
    ConsumptionPattern, ReorderPrediction, SalesAlert, AIInsight
)
from backend.analyzer import process_consumption_for_institution_product

app = Flask(__name__)
app.config.from_object(Config)

# Enable CORS for frontend requests
CORS(app)

# Initialize database
init_db(app)

# Initialization skipped for serverless performance

# Helper to normalize dates
def parse_date(date_str):
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except Exception:
        return date.today()

# =====================================================
# REST ENDPOINTS
# =====================================================

# 1. Static Metadata Endpoints (for Frontend Selectors)
@app.route('/api/metadata', methods=['GET'])
def get_metadata():
    try:
        insts = Institution.query.filter_by(status='ACTIVE').all()
        prods = Product.query.filter_by(status='ACTIVE').all()
        cats = ProductCategory.query.all()
        return jsonify({
            'success': True,
            'institutions': [inst.to_dict() for inst in insts],
            'products': [p.to_dict() for p in prods],
            'categories': [c.to_dict() for c in cats]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
@app.route('/api/institutions', methods=['GET'])
def get_institutions():
    try:
        insts = Institution.query.filter_by(status='ACTIVE').all()
        return jsonify({
            'success': True,
            'data': [inst.to_dict() for inst in insts]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/products', methods=['GET'])
def get_products():
    try:
        prods = Product.query.filter_by(status='ACTIVE').all()
        return jsonify({
            'success': True,
            'data': [p.to_dict() for p in prods]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/categories', methods=['GET'])
def get_categories():
    try:
        cats = ProductCategory.query.all()
        return jsonify({
            'success': True,
            'data': [c.to_dict() for c in cats]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/customers', methods=['GET'])
def get_customers():
    try:
        inst_id = request.args.get('institution_id')
        query = Customer.query
        if inst_id:
            query = query.filter(Customer.institution_id == inst_id)
        customers = query.all()
        return jsonify({
            'success': True,
            'data': [c.to_dict() for c in customers]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# 2. POST /api/orders (Create Order)
@app.route('/api/orders', methods=['POST'])
def create_order():
    try:
        data = request.get_json() or {}
        
        # 1. Validation
        errors = []
        inst_id = data.get('institution_id')
        order_date_str = data.get('order_date')
        items = data.get('items', [])

        if not inst_id:
            errors.append("Institution ID is required")
        if not order_date_str:
            errors.append("Order date is required")
        if not items or len(items) == 0:
            errors.append("Order must contain at least one product item")

        # Validate items
        for idx, item in enumerate(items):
            p_id = item.get('product_id')
            qty = item.get('quantity')
            price = item.get('unit_price')

            if not p_id:
                errors.append(f"Product ID is missing in item {idx + 1}")
            if qty is None or int(qty) <= 0:
                errors.append(f"Quantity must be greater than zero in item {idx + 1}")
            if price is None or float(price) <= 0:
                errors.append(f"Unit price must be greater than zero in item {idx + 1}")

        if errors:
            return jsonify({
                'success': False,
                'message': "Validation failed",
                'errors': errors
            }), 422

        # 2. Check institution exists
        inst = Institution.query.get(inst_id)
        if not inst:
            return jsonify({
                'success': False,
                'message': f"Institution with ID {inst_id} not found"
            }), 404

        cust_id = data.get('customer_id')
        if cust_id:
            cust = Customer.query.get(cust_id)
            if not cust or cust.institution_id != inst_id:
                cust_id = None # reset if invalid
        
        # If no customer specified, default to first customer of institution if exists
        if not cust_id and inst.customers:
            cust_id = inst.customers[0].customer_id

        # 3. Create Order
        o_date = parse_date(order_date_str)
        new_order = Order(
            institution_id=inst_id,
            customer_id=cust_id,
            order_date=o_date,
            remarks=data.get('remarks', ''),
            order_status='PLACED'
        )
        db.session.add(new_order)
        db.session.commit()

        # 4. Insert items and sum up total
        total_amount = Decimal('0.00')
        for item in items:
            p_id = item.get('product_id')
            qty = int(item.get('quantity'))
            price = Decimal(str(item.get('unit_price')))
            
            product_record = Product.query.get(p_id)
            tax = product_record.tax if product_record and product_record.tax else Decimal('0.00')
            
            line_total = qty * (price + tax)
            total_amount += line_total

            order_item = OrderItem(
                order_id=new_order.order_id,
                product_id=p_id,
                quantity=qty,
                unit_price=price,
                tax=tax,
                line_total=line_total
            )
            db.session.add(order_item)

        new_order.total_amount = total_amount
        db.session.commit()

        # 5. Automatically run consumption process for the items ordered
        processed_results = []
        for item in items:
            p_id = item.get('product_id')
            res = process_consumption_for_institution_product(inst_id, p_id, current_date=o_date)
            if res:
                processed_results.append(res)

        return jsonify({
            'success': True,
            'message': "Order created successfully",
            'data': {
                'order_id': new_order.order_id,
                'total_amount': float(total_amount),
                'status': new_order.order_status,
                'processed_predictions': processed_results
            }
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': "Database operation failed.",
            'errors': [str(e)]
        }), 500

# 3. GET /api/records (List orders with pagination & filters)
@app.route('/api/records', methods=['GET'])
def list_records():
    try:
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 20))
        status = request.args.get('status')
        inst_id = request.args.get('institution_id')
        prod_id = request.args.get('product_id')
        search = request.args.get('search')

        query = Order.query

        if status:
            query = query.filter(Order.order_status == status)
        if inst_id:
            query = query.filter(Order.institution_id == inst_id)
        if prod_id:
            query = query.join(OrderItem).filter(OrderItem.product_id == prod_id)
        if search:
            query = query.join(Institution).filter(Institution.institution_name.ilike(f"%{search}%"))

        # Sort by date descending
        query = query.order_by(Order.order_date.desc())

        # Pagination
        pagination = query.paginate(page=page, per_page=limit, error_out=False)
        orders = pagination.items

        results = []
        for o in orders:
            # Gather item summaries
            items_list = []
            for item in o.items:
                items_list.append({
                    'product_name': item.product.product_name if item.product else "Unknown",
                    'quantity': item.quantity,
                    'unit_price': float(item.unit_price)
                })
            
            o_dict = o.to_dict()
            o_dict['items_summary'] = items_list
            results.append(o_dict)

        return jsonify({
            'success': True,
            'total_records': pagination.total,
            'page': page,
            'limit': limit,
            'data': results
        }), 200

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# 4. GET /api/records/:id (View detailed order record)
@app.route('/api/records/<int:order_id>', methods=['GET'])
def get_order_detail(order_id):
    try:
        order = Order.query.get(order_id)
        if not order:
            return jsonify({
                'success': False,
                'message': "Record not found"
            }), 404

        # Join product items
        items = []
        for item in order.items:
            # Find the consumption pattern and prediction for this product/institution
            pattern = ConsumptionPattern.query.filter_by(
                institution_id=order.institution_id,
                product_id=item.product_id
            ).order_by(ConsumptionPattern.consumption_year.desc(), ConsumptionPattern.consumption_month.desc()).first()

            prediction = ReorderPrediction.query.filter_by(
                institution_id=order.institution_id,
                product_id=item.product_id
            ).first()

            items.append({
                'product_id': item.product_id,
                'product_name': item.product.product_name if item.product else "Unknown SKU",
                'sku_code': item.product.sku_code if item.product else "N/A",
                'quantity': item.quantity,
                'unit_price': float(item.unit_price),
                'line_total': float(item.line_total),
                'consumption_analysis': {
                    'monthly_usage': float(pattern.total_quantity_consumed) if pattern else 0.0,
                    'trend': pattern.usage_trend if pattern else "STABLE"
                } if pattern else None,
                'reorder_prediction': {
                    'predicted_date': prediction.predicted_reorder_date.isoformat() if (prediction and prediction.predicted_reorder_date) else None,
                    'days_remaining': prediction.days_until_reorder if prediction else None,
                    'confidence_score': float(prediction.confidence_score) if prediction else 0.0,
                    'risk_level': prediction.risk_level if prediction else "LOW",
                    'recommendation': prediction.recommendation if prediction else ""
                } if prediction else None
            })

        # Find general consumption pattern and reorders for all products purchased by this inst
        # to construct the detail screen context
        prediction_summary = ReorderPrediction.query.filter_by(institution_id=order.institution_id).all()
        predictions_data = [p.to_dict() for p in prediction_summary]

        data = {
            'order_id': order.order_id,
            'institution': {
                'institution_id': order.institution.institution_id,
                'institution_name': order.institution.institution_name,
                'institution_type': order.institution.institution_type,
                'contact_person': order.institution.contact_person,
                'email': order.institution.email,
                'phone': order.institution.phone,
                'location': f"{order.institution.city or ''}, {order.institution.state or ''}",
                'address': order.institution.address
            },
            'customer': {
                'customer_id': order.customer.customer_id,
                'customer_name': order.customer.customer_name,
                'designation': order.customer.designation,
                'email': order.customer.email,
                'phone': order.customer.phone
            } if order.customer else None,
            'order': {
                'order_date': order.order_date.isoformat(),
                'status': order.order_status,
                'total_amount': float(order.total_amount),
                'remarks': order.remarks
            },
            'items': items,
            'institution_predictions': predictions_data
        }

        return jsonify({
            'success': True,
            'data': data
        }), 200

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# 5. POST /api/process-consumption (Trigger analyzer manually)
@app.route('/api/process-consumption', methods=['POST'])
def process_consumption():
    try:
        data = request.get_json() or {}
        inst_id = data.get('institution_id')
        prod_id = data.get('product_id')
        ref_date_str = data.get('current_date') # optional testing override

        if not inst_id or not prod_id:
            return jsonify({
                'success': False,
                'message': "Institution ID and Product ID are required."
            }), 400

        ref_date = parse_date(ref_date_str) if ref_date_str else date.today()

        res = process_consumption_for_institution_product(inst_id, prod_id, current_date=ref_date)
        
        if res is None:
            return jsonify({
                'success': False,
                'message': "No historical orders found for the specified customer/product combination."
            }), 404

        return jsonify({
            'success': True,
            'message': "Analysis completed successfully",
            'data': res
        }), 200

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# 6. GET /api/dashboard (Dashboard Analytics)
@app.route('/api/dashboard', methods=['GET'])
def get_dashboard_data():
    try:
        inst_id = request.args.get('institution_id')
        cat_id = request.args.get('category_id')
        from_date_str = request.args.get('from_date')
        to_date_str = request.args.get('to_date')

        # Baseline filters
        orders_q = Order.query
        insts_q = Institution.query.filter_by(status='ACTIVE')
        alerts_q = SalesAlert.query.filter_by(alert_status='OPEN')
        preds_q = ReorderPrediction.query.filter_by(prediction_status='PENDING')

        if inst_id:
            orders_q = orders_q.filter(Order.institution_id == inst_id)
            alerts_q = alerts_q.filter(SalesAlert.institution_id == inst_id)
            preds_q = preds_q.filter(ReorderPrediction.institution_id == inst_id)

        if from_date_str:
            orders_q = orders_q.filter(Order.order_date >= parse_date(from_date_str))
        if to_date_str:
            orders_q = orders_q.filter(Order.order_date <= parse_date(to_date_str))

        if cat_id:
            orders_q = orders_q.join(OrderItem).join(Product).filter(Product.category_id == cat_id)
            preds_q = preds_q.join(Product).filter(Product.category_id == cat_id)

        # 1. Total Institutions Count
        total_insts = insts_q.count() if not inst_id else 1

        # 2. Active Customers (unique customers in orders)
        active_custs = db.session.query(Order.customer_id).filter(Order.customer_id != None)
        if inst_id:
            active_custs = active_custs.filter(Order.institution_id == inst_id)
        active_custs_count = active_custs.distinct().count()

        # 3. Monthly Orders (Total order count in filtered context)
        total_orders = orders_q.count()

        # 4. Open Alerts
        alerts_count = alerts_q.count()

        # 5. High Risk Accounts (unique institutions with HIGH risk predictions)
        high_risk_institutions = db.session.query(ReorderPrediction.institution_id).filter(
            ReorderPrediction.risk_level == 'HIGH',
            ReorderPrediction.prediction_status == 'PENDING'
        )
        if inst_id:
            high_risk_institutions = high_risk_institutions.filter(ReorderPrediction.institution_id == inst_id)
        high_risk_count = high_risk_institutions.distinct().count()

        # 6. Category-wise consumption summary (Category name -> quantity)
        cat_summary_query = db.session.query(
            ProductCategory.category_name,
            db.func.sum(OrderItem.quantity)
        ).join(Product, OrderItem.product_id == Product.product_id)\
         .join(ProductCategory, Product.category_id == ProductCategory.category_id)\
         .join(Order, OrderItem.order_id == Order.order_id)
        
        if inst_id:
            cat_summary_query = cat_summary_query.filter(Order.institution_id == inst_id)
        if from_date_str:
            cat_summary_query = cat_summary_query.filter(Order.order_date >= parse_date(from_date_str))
        if to_date_str:
            cat_summary_query = cat_summary_query.filter(Order.order_date <= parse_date(to_date_str))

        cat_summary = {}
        for cat_name, qty in cat_summary_query.group_by(ProductCategory.category_name).all():
            cat_summary[cat_name] = int(qty or 0)

        # 7. Monthly purchase trend (Year-Month -> Total Quantity)
        # SQLite vs Postgres date grouping compatibility
        trend_query = db.session.query(
            Order.order_date,
            OrderItem.quantity
        ).join(Order, OrderItem.order_id == Order.order_id)

        if inst_id:
            trend_query = trend_query.filter(Order.institution_id == inst_id)
        if cat_id:
            trend_query = trend_query.join(Product).filter(Product.category_id == cat_id)
        if from_date_str:
            trend_query = trend_query.filter(Order.order_date >= parse_date(from_date_str))
        if to_date_str:
            trend_query = trend_query.filter(Order.order_date <= parse_date(to_date_str))

        monthly_trend = {}
        for order_date, qty in trend_query.all():
            if order_date:
                month_key = order_date.strftime("%Y-%m")
                monthly_trend[month_key] = monthly_trend.get(month_key, 0) + int(qty or 0)

        # Sort monthly trend
        sorted_trend = [{'month': k, 'quantity': v} for k, v in sorted(monthly_trend.items())]

        return jsonify({
            'success': True,
            'data': {
                'total_institutions': total_insts,
                'active_customers': active_custs_count,
                'monthly_orders': total_orders,
                'reorder_alerts': alerts_count,
                'high_risk_accounts': high_risk_count,
                'consumption_summary': cat_summary,
                'monthly_usage_trend': sorted_trend
            }
        }), 200

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# 7. GET /api/reorder-predictions (List all pending reorder predictions)
@app.route('/api/reorder-predictions', methods=['GET'])
def get_predictions():
    try:
        preds = ReorderPrediction.query.filter_by(prediction_status='PENDING')\
                                      .order_by(ReorderPrediction.days_until_reorder.asc())\
                                      .all()
        return jsonify({
            'success': True,
            'data': [p.to_dict() for p in preds]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# 8. GET /api/alerts (List active sales alerts)
@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    try:
        alerts = SalesAlert.query.filter_by(alert_status='OPEN')\
                                 .order_by(SalesAlert.created_at.desc())\
                                 .all()
        return jsonify({
            'success': True,
            'data': [a.to_dict() for a in alerts]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# 9. GET /api/insights/:institutionId (Get AI insights for specific customer)
@app.route('/api/insights/<int:institution_id>', methods=['GET'])
def get_insights(institution_id):
    try:
        inst = Institution.query.get(institution_id)
        if not inst:
            return jsonify({
                'success': False,
                'message': "Institution not found"
            }), 404

        insights = AIInsight.query.filter_by(institution_id=institution_id)\
                                  .order_by(AIInsight.generated_at.desc())\
                                  .all()
        
        return jsonify({
            'success': True,
            'data': {
                'institution_name': inst.institution_name,
                'insights': [i.insight_text for i in insights]
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
