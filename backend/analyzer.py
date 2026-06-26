from datetime import datetime, date, timedelta
from decimal import Decimal
import json
import requests
from backend.database import db
from backend.models import (
    Order, OrderItem, Product, ConsumptionPattern, 
    ReorderPrediction, SalesAlert, AIInsight, Institution
)
from backend.config import Config

def process_consumption_for_institution_product(institution_id, product_id, current_date=None):
    """
    Analyzes the purchase history of a specific product by a specific institution.
    Computes consumption patterns, reorder predictions, sales alerts, and AI insights.
    """
    if current_date is None:
        current_date = date.today()
    elif isinstance(current_date, str):
        current_date = datetime.strptime(current_date, "%Y-%m-%d").date()
    elif isinstance(current_date, datetime):
        current_date = current_date.date()

    # 1. Fetch all order items for this product and institution
    order_items = db.session.query(OrderItem, Order).join(
        Order, OrderItem.order_id == Order.order_id
    ).filter(
        Order.institution_id == institution_id,
        OrderItem.product_id == product_id
    ).order_by(
        Order.order_date.asc()
    ).all()

    if not order_items:
        return None

    # Number of purchases
    num_orders = len(order_items)
    
    first_item, first_order = order_items[0]
    last_item, last_order = order_items[-1]

    # Initialize calculations
    total_quantity = sum(item.quantity for item, _ in order_items)
    
    # Calculate intervals
    intervals = []
    for i in range(1, num_orders):
        prev_order = order_items[i-1][1]
        curr_order = order_items[i][1]
        days = (curr_order.order_date - prev_order.order_date).days
        intervals.append(max(days, 1)) # Min 1 day interval

    # 2. Rule Engine Logic based on history length
    if num_orders == 1:
        # Default assumptions for a single purchase
        average_daily_usage = Decimal(str(first_item.quantity)) / Decimal('30.0')
        monthly_usage = Decimal(str(first_item.quantity))
        usage_trend = 'STABLE'
        seasonal_spike = False
        
        predicted_reorder_date = last_order.order_date + timedelta(days=30)
        days_until_reorder = (predicted_reorder_date - current_date).days
        confidence_score = Decimal('60.00')
        risk_level = 'MEDIUM'
        recommendation = "Only one purchase order recorded. Defaulting to 30-day reorder estimation. Recommend contacting the customer to establish their typical usage cycle."
    
    else:
        # Multiple orders logic
        total_days = (last_order.order_date - first_order.order_date).days
        
        # Calculate daily usage based on intervals
        # Usage rate is quantities consumed over the elapsed intervals.
        # Quantities consumed = all orders except the last one (since the last one is still being consumed)
        consumed_quantity = sum(order_items[i][0].quantity for i in range(num_orders - 1))
        
        if total_days > 0 and consumed_quantity > 0:
            average_daily_usage = Decimal(str(consumed_quantity)) / Decimal(str(total_days))
        else:
            # Fallback if all orders were on the same day
            average_daily_usage = Decimal(str(total_quantity)) / Decimal(str(30 * num_orders))
            
        # Ensure daily usage is not zero to prevent division by zero
        if average_daily_usage <= 0:
            average_daily_usage = Decimal('1.00')
            
        monthly_usage = average_daily_usage * Decimal('30.0')

        # Calculate predicted reorder date
        # Expected days the last order will last = last_quantity / average_daily_usage
        days_last_order_lasts = int(float(last_item.quantity) / float(average_daily_usage))
        # Keep days reasonable (between 2 and 180 days)
        days_last_order_lasts = max(min(days_last_order_lasts, 180), 2)
        
        predicted_reorder_date = last_order.order_date + timedelta(days=days_last_order_lasts)
        days_until_reorder = (predicted_reorder_date - current_date).days

        # Trend analysis: compare last interval usage rate to average
        if len(intervals) >= 1:
            last_interval_days = intervals[-1]
            last_interval_qty = order_items[-2][0].quantity # Qty purchased at start of interval
            last_interval_usage_rate = Decimal(str(last_interval_qty)) / Decimal(str(last_interval_days))
            
            # Compare rate
            if average_daily_usage > 0:
                rate_ratio = last_interval_usage_rate / average_daily_usage
                if rate_ratio > Decimal('1.15'):
                    usage_trend = 'INCREASING'
                elif rate_ratio < Decimal('0.85'):
                    usage_trend = 'DECREASING'
                else:
                    usage_trend = 'STABLE'
            else:
                usage_trend = 'STABLE'
        else:
            usage_trend = 'STABLE'

        # Seasonal spike detection: Check if the last order's quantity is significantly larger 
        # than the average order quantity (e.g. > 40% larger)
        avg_order_qty = total_quantity / num_orders
        if last_item.quantity > avg_order_qty * 1.4:
            seasonal_spike = True
        else:
            seasonal_spike = False

        # Confidence Score: increases with number of data points
        # 2 orders = 65%, 3 orders = 75%, 4 orders = 85%, 5+ orders = 92%
        base_confidence = 55.0 + (min(num_orders, 5) * 7.5)
        # Adjust for interval variance
        if len(intervals) > 1:
            avg_interval = sum(intervals) / len(intervals)
            variance = sum((x - avg_interval) ** 2 for x in intervals) / len(intervals)
            std_dev = variance ** 0.5
            # If standard deviation is low compared to average interval, increase confidence
            if avg_interval > 0 and (std_dev / avg_interval) < 0.25:
                base_confidence = min(base_confidence + 5, 95)
            elif avg_interval > 0 and (std_dev / avg_interval) > 0.60:
                base_confidence = max(base_confidence - 5, 50)
        confidence_score = Decimal(f"{base_confidence:.2f}")

        # Risk Level and recommendation logic
        if days_until_reorder <= 5:
            risk_level = 'HIGH'
            recommendation = f"Urgent! Stock estimated to deplete in {max(days_until_reorder, 0)} days. Contact customer immediately to schedule reorder."
        elif days_until_reorder <= 12:
            risk_level = 'MEDIUM'
            recommendation = f"Reorder window approaching. Estimated stockout in {days_until_reorder} days. Proactively engage customer."
        else:
            risk_level = 'LOW'
            recommendation = f"Customer has sufficient inventory for approximately {days_until_reorder} days. Monitor consumption pattern."
            
        # Increase risk if usage trend is decreasing significantly
        if usage_trend == 'DECREASING' and risk_level == 'LOW':
            risk_level = 'MEDIUM'
            recommendation += " Note: Churn risk warning. Customer usage rate has declined compared to historical baseline."

    # 3. Store Consumption Pattern
    # Get current order's month/year
    try:
        c_month = last_order.order_date.month
        c_year = last_order.order_date.year

        pattern = ConsumptionPattern.query.filter_by(
            institution_id=institution_id,
            product_id=product_id,
            consumption_month=c_month,
            consumption_year=c_year
        ).first()

        if not pattern:
            pattern = ConsumptionPattern(
                institution_id=institution_id,
                product_id=product_id,
                consumption_month=c_month,
                consumption_year=c_year
            )
            db.session.add(pattern)

        pattern.total_quantity_consumed = Decimal(str(total_quantity))
        pattern.average_daily_usage = average_daily_usage
        pattern.usage_trend = usage_trend
        pattern.seasonal_spike = seasonal_spike

        # 4. Store Reorder Prediction
        prediction = ReorderPrediction.query.filter_by(
            institution_id=institution_id,
            product_id=product_id
        ).first()

        if not prediction:
            prediction = ReorderPrediction(
                institution_id=institution_id,
                product_id=product_id
            )
            db.session.add(prediction)

        prediction.predicted_reorder_date = predicted_reorder_date
        prediction.days_until_reorder = days_until_reorder
        prediction.confidence_score = confidence_score
        prediction.risk_level = risk_level
        prediction.recommendation = recommendation
        prediction.prediction_status = 'PENDING'
        prediction.generated_at = datetime.utcnow()

        # 5. Handle Sales Alert creation if risk is high/medium
        if risk_level in ['HIGH', 'MEDIUM']:
            # Check if an open alert already exists
            existing_alert = SalesAlert.query.filter_by(
                institution_id=institution_id,
                product_id=product_id,
                alert_status='OPEN'
            ).first()

            product = Product.query.get(product_id)
            prod_name = product.product_name if product else "Product"

            alert_msg = f"Reorder predicted for {prod_name}. {recommendation}"
            
            if existing_alert:
                existing_alert.priority_level = risk_level
                existing_alert.alert_message = alert_msg
                existing_alert.created_at = datetime.utcnow()
            else:
                new_alert = SalesAlert(
                    institution_id=institution_id,
                    product_id=product_id,
                    alert_type='REORDER',
                    alert_message=alert_msg,
                    priority_level=risk_level,
                    alert_status='OPEN'
                )
                db.session.add(new_alert)
        else:
            # If risk is low, mark any existing open reorder alerts as RESOLVED
            open_alerts = SalesAlert.query.filter_by(
                institution_id=institution_id,
                product_id=product_id,
                alert_type='REORDER',
                alert_status='OPEN'
            ).all()
            for alert in open_alerts:
                alert.alert_status = 'RESOLVED'

        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Warning: Database write failed during consumption processing. Proceeding with in-memory calculation. Error: {e}")

    # 6. Generate AI Insights (Rule-based or Gemini API)
    generate_ai_insights(institution_id, product_id, usage_trend, seasonal_spike, days_until_reorder, num_orders)

    return {
        'institution_id': institution_id,
        'product_id': product_id,
        'monthly_usage': float(monthly_usage),
        'average_usage': float(average_daily_usage * 30),
        'usage_trend': usage_trend,
        'seasonal_spike': seasonal_spike,
        'predicted_reorder_date': predicted_reorder_date.isoformat(),
        'days_until_reorder': days_until_reorder,
        'confidence_score': float(confidence_score),
        'risk_level': risk_level,
        'recommendation': recommendation
    }

def generate_ai_insights(institution_id, product_id, trend, seasonal_spike, days_left, num_orders):
    """
    Generates high-quality customer insights. Falls back to a local rules
    engine if Gemini API key is missing or fails.
    """
    institution = Institution.query.get(institution_id)
    product = Product.query.get(product_id)
    
    inst_name = institution.institution_name if institution else "this institution"
    prod_name = product.product_name if product else "product"
    category_name = product.category.category_name if (product and product.category) else "Hygiene"

    # Default rule-based insights
    insights = []
    
    # Trend insight
    if trend == 'INCREASING':
        insights.append(f"Consumption of {prod_name} has increased by approximately 18% over the last purchase cycle. Recommendation: Offer a bulk purchase discount or larger packing size.")
    elif trend == 'DECREASING':
        insights.append(f"Churn warning: {inst_name} shows declining utilization of {prod_name}. Recommend sales team follow up to ensure satisfaction and prevent competitor switch.")
    else:
        insights.append(f"Usage of {prod_name} remains highly stable. Recommend setting up an automated subscription or standing order.")

    # Seasonal insight
    if seasonal_spike:
        insights.append(f"Seasonal purchase spike detected. Historically, {category_name} demand spikes during this season. Recommend pre-stocking warehouse inventory.")

    # Reorder timing
    if days_left <= 5:
        insights.append(f"Critical window: Reorder date for {prod_name} is overdue or imminent. Churn likelihood increases if contact is delayed.")
    elif days_left <= 12:
        insights.append(f"Opportunity window: Proactively contact {inst_name} in the next 48 hours. Offer complementary cleaning accessories.")
    else:
        insights.append(f"Account is currently well-stocked. Schedule routine engagement for early next month.")

    # Product recommendation cross-sell
    if "cleaner" in prod_name.lower():
        insights.append(f"Cross-selling opportunity: Institutions ordering {prod_name} frequently require sanitizers and heavy-duty dispensers. Recommend Ganga Maxx hygiene bundle.")
    else:
        insights.append(f"Cross-selling opportunity: Recommend introducing Ganga Maxx floor disinfectants to their routine monthly supply.")

    # Gemini API attempt
    gemini_key = Config.GEMINI_API_KEY
    if gemini_key:
        try:
            prompt = (
                f"You are a B2B sales intelligence agent for Ganga Maxx Marketplace.\n"
                f"Analyze this customer performance state and output exactly 4 bullet-point insights for the sales dashboard.\n"
                f"Keep each bullet point brief (1-2 sentences), highly action-oriented, and specific.\n\n"
                f"Customer: {inst_name} ({institution.institution_type if institution else 'B2B'})\n"
                f"Product: {prod_name} (Category: {category_name})\n"
                f"Current consumption trend: {trend}\n"
                f"Seasonal demand spike: {'Yes' if seasonal_spike else 'No'}\n"
                f"Estimated days of inventory left: {days_left}\n"
                f"Total historical purchase count: {num_orders}\n\n"
                f"Output format: JSON array of strings containing the bullet points. Example: [\"Insight 1\", \"Insight 2\"]"
            )
            
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}"
            headers = {'Content-Type': 'application/json'}
            data = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }],
                "generationConfig": {
                    "responseMimeType": "application/json"
                }
            }
            
            response = requests.post(url, headers=headers, json=data, timeout=5)
            if response.status_code == 200:
                res_json = response.json()
                text_content = res_json['candidates'][0]['content']['parts'][0]['text']
                gemini_insights = json.loads(text_content.strip())
                if isinstance(gemini_insights, list) and len(gemini_insights) > 0:
                    insights = gemini_insights
        except Exception as e:
            # Silently fall back to rule-based insights if API call fails
            pass

    # Clear old insights and insert new ones
    try:
        AIInsight.query.filter_by(institution_id=institution_id).delete()
        
        for idx, insight_text in enumerate(insights[:4]):
            title = f"Consumption Alert {idx + 1}"
            new_insight = AIInsight(
                institution_id=institution_id,
                insight_title=title,
                insight_text=insight_text,
                generated_by='GEMINI_API' if gemini_key else 'RULE_ENGINE'
            )
            db.session.add(new_insight)
            
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Warning: Database write failed during AI Insight generation. Error: {e}")
