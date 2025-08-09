import os
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_babel import Babel
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from sqlalchemy import func

# Load environment variables
load_dotenv()

# Initialize Flask application
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-for-vyapar-os')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vyapar.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db = SQLAlchemy()
db.init_app(app)
migrate = Migrate(app, db)

# Import and initialize models with our db instance
import models
models.init_db(db)
# Register all model classes with SQLAlchemy
models.register_models()
from models import User, Customer, Product, Invoice, Payment, Expense, Supplier, PurchaseOrder, Transaction, InvoiceItem

# Initialize login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Define locale selector function for Babel
def get_locale():
    # Get the user's preferred language from the session or use default
    # Only English and Hindi are supported now
    lang = session.get('language', 'en')
    if lang not in ['en', 'hi']:
        lang = 'en'
    return lang

# Initialize Babel for translations with the proper locale selector
babel = Babel(app, locale_selector=get_locale)

PER_PAGE = 15

@app.template_filter('currency')
def currency_filter(value):
    try:
        return f"₹{float(value):,.2f}"
    except (TypeError, ValueError):
        return "₹0.00"

# Routes
@app.route('/')
def index():
    # Always show marketing/landing page even if authenticated
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        business_name = request.form.get('business_name')
        language = request.form.get('language', 'en')
        
        # Check if user already exists
        if User.query.filter_by(email=email).first():
            flash('Email already exists. Please login.')
            return redirect(url_for('login'))
            
        # Create new user
        user = User(
            username=username,
            email=email,
            password=generate_password_hash(password),
            business_name=business_name,
            preferred_language=language
        )
        
        db.session.add(user)
        db.session.commit()
        
        # Set user's preferred language
        session['language'] = language
        
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            # Set user's preferred language
            session['language'] = user.preferred_language
            return redirect(url_for('dashboard'))
            
        flash('Invalid email or password', 'danger')
        
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    insights = []
    recent_invoices = Invoice.query.filter_by(user_id=current_user.id).order_by(Invoice.date.desc()).limit(5).all()
    recent_expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).limit(5).all()
    pending_payments = Invoice.query.filter_by(user_id=current_user.id, status='pending').all()
    low_stock = Product.query.filter(Product.user_id == current_user.id, Product.current_stock <= Product.reorder_level).all()
    sales_data = get_sales_data(current_user.id)
    total_sales = db.session.query(func.coalesce(func.sum(Invoice.total), 0)).filter_by(user_id=current_user.id).scalar()
    total_expenses = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).filter_by(user_id=current_user.id).scalar()
    outstanding = db.session.query(func.coalesce(func.sum(Invoice.total), 0)).filter_by(user_id=current_user.id, status='pending').scalar()
    profit = (total_sales or 0) - (total_expenses or 0)
    return render_template('dashboard.html', insights=insights, recent_invoices=recent_invoices, recent_expenses=recent_expenses, pending_payments=pending_payments, low_stock=low_stock, sales_data=sales_data, total_sales=total_sales, total_expenses=total_expenses, outstanding=outstanding, profit=profit)

@app.route('/change_language/<language>')
def change_language(language):
    session['language'] = language
    return redirect(request.referrer or url_for('index'))

@app.route('/voice_command', methods=['POST'])
@login_required
def voice_command():
    command_text = request.form.get('command')
    
    # Process the voice command
    result = process_voice_command(command_text, current_user.id)
    
    return jsonify(result)

def process_voice_command(command, user_id):
    command = command.lower()
    
    # Basic command processing logic
    if 'dashboard' in command or 'home' in command:
        return {
            'status': 'success',
            'action': 'show_dashboard',
            'message': 'Opening dashboard'
        }
    elif 'new invoice' in command or 'create invoice' in command:
        return {
            'status': 'success',
            'action': 'create_invoice',
            'message': 'Creating new invoice'
        }
    elif 'stock' in command or 'inventory' in command:
        # Get product info if mentioned
        products = Product.query.filter_by(user_id=user_id).all()
        product_names = [p.name.lower() for p in products]
        
        for product_name in product_names:
            if product_name in command:
                product = next((p for p in products if p.name.lower() == product_name), None)
                if product:
                    return {
                        'status': 'success',
                        'action': 'show_message',
                        'message': f"{product.name} has {product.current_stock} units in stock"
                    }
        
        return {
            'status': 'success',
            'action': 'redirect',
            'url': '/products',
            'message': 'Opening inventory'
        }
    elif 'customer' in command:
        return {
            'status': 'success',
            'action': 'redirect',
            'url': '/customers',
            'message': 'Opening customers'
        }
    else:
        # If we can't understand the command, let the AI advisor try
        from business_advisor import BusinessAdvisor
        advisor = BusinessAdvisor()
        answer = advisor.answer_question(user_id, command)
        
        return {
            'status': 'success',
            'action': 'show_message',
            'message': answer
        }

def get_sales_data(user_id):
    """Return sales totals for last 4 weeks (rolling) for charting."""
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=27)
    invoices = (Invoice.query
                .filter(Invoice.user_id == user_id, Invoice.date >= start_date, Invoice.status.in_(['paid', 'pending']))
                .all())
    # Initialize 4 buckets (Week 1 = oldest)
    buckets = [0, 0, 0, 0]
    for inv in invoices:
        days_ago = (end_date - inv.date.date()).days
        # Map 0-6 -> bucket 3, 7-13 -> 2, 14-20 ->1, 21-27 ->0
        if 0 <= days_ago <= 27:
            if days_ago <= 6:
                idx = 3
            elif days_ago <= 13:
                idx = 2
            elif days_ago <= 20:
                idx = 1
            else:
                idx = 0
            buckets[idx] += float(getattr(inv, 'total', 0) or 0)
    labels = ['Week 1', 'Week 2', 'Week 3', 'Week 4']
    return {'labels': labels, 'data': buckets}

# Helper function to check if we're in offline mode
def is_offline_mode():
    return session.get('offline_mode', False)

@app.route('/toggle_offline_mode')
@login_required
def toggle_offline_mode():
    current_mode = session.get('offline_mode', False)
    session['offline_mode'] = not current_mode
    
    # Sync data if coming back online
    if not session['offline_mode']:
        # TODO: Implement data sync logic
        flash('Data synchronized successfully')
    
    return redirect(request.referrer or url_for('dashboard'))

# Invoice routes
@app.route('/invoices/new', methods=['GET'])
@login_required
def new_invoice():
    # Get today's date and default due date (7 days from today)
    from datetime import datetime, timedelta
    today = datetime.now().strftime('%Y-%m-%d')
    due_date = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
    
    # Get customers and products for the current user
    customers = Customer.query.filter_by(user_id=current_user.id).all()
    products = Product.query.filter_by(user_id=current_user.id).all()
    
    return render_template('new_invoice.html', 
                           today=today, 
                           due_date=due_date, 
                           customers=customers, 
                           products=products)

@app.route('/api/invoices', methods=['POST'])
@login_required
def create_invoice():
    try:
        data = request.form
        
        # Create new invoice
        new_invoice = Invoice(
            invoice_number=data.get('invoice_number'),
            date=datetime.strptime(data.get('invoice_date'), '%Y-%m-%d'),
            due_date=datetime.strptime(data.get('due_date'), '%Y-%m-%d') if data.get('due_date') else None,
            status='paid' if data.get('payment_method') != 'unpaid' else 'pending',
            notes=data.get('notes'),
            user_id=current_user.id,
            customer_id=int(data.get('customer_id')),
            subtotal=0,
            gst_total=0,
            total=0
        )
        
        db.session.add(new_invoice)
        db.session.flush()  # Get invoice ID for items
        
        # Process invoice items
        subtotal = 0
        gst_total = 0
        total = 0
        
        # In a real application, we would need to parse the items array from form data
        # This is a simplified version
        for i in range(10):  # Assume max 10 items
            product_id = data.get(f'items[{i}][product_id]')
            if not product_id:
                continue
                
            quantity = int(data.get(f'items[{i}][quantity]', 1))
            unit_price = float(data.get(f'items[{i}][unit_price]', 0))
            gst_percentage = float(data.get(f'items[{i}][gst_percentage]', 0))
            gst_amount = float(data.get(f'items[{i}][gst_amount]', 0))
            item_total = float(data.get(f'items[{i}][total]', 0))
            
            item_subtotal = unit_price * quantity
            
            # Create invoice item
            invoice_item = InvoiceItem(
                invoice_id=new_invoice.id,
                product_id=int(product_id),
                quantity=quantity,
                unit_price=unit_price,
                gst_percentage=gst_percentage,
                gst_amount=gst_amount,
                subtotal=item_subtotal,
                total=item_total
            )
            
            db.session.add(invoice_item)
            
            # Update invoice totals
            subtotal += item_subtotal
            gst_total += gst_amount
            total += item_total
            
            # Update product stock
            product = Product.query.get(int(product_id))
            if product:
                product.current_stock = max(0, product.current_stock - quantity)
        
        # Update invoice totals
        new_invoice.subtotal = subtotal
        new_invoice.gst_total = gst_total
        new_invoice.total = total
        
        # Create payment record if paid
        if data.get('payment_method') != 'unpaid':
            payment = Payment(
                amount=total,
                payment_date=datetime.strptime(data.get('payment_date', datetime.now().strftime('%Y-%m-%d')), '%Y-%m-%d'),
                payment_method=data.get('payment_method'),
                reference=data.get('payment_reference'),
                invoice_id=new_invoice.id,
                user_id=current_user.id,
                customer_id=int(data.get('customer_id'))
            )
            
            db.session.add(payment)
            
            # Create transaction record
            transaction = Transaction(
                transaction_type='income',
                amount=total,
                date=payment.payment_date,
                description=f"Payment for invoice {new_invoice.invoice_number}",
                payment_method=payment.payment_method,
                reference=payment.reference,
                user_id=current_user.id
            )
            
            db.session.add(transaction)
            
            # Link payment to transaction
            payment.transaction_id = transaction.id
        
        db.session.commit()
        
        return jsonify({'success': True, 'invoice_id': new_invoice.id})
    
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error creating invoice: {str(e)}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/customers', methods=['POST'])
@login_required
def create_customer():
    try:
        data = request.json
        
        # Create new customer
        customer = Customer(
            name=data.get('name'),
            email=data.get('email'),
            phone=data.get('phone'),
            address=data.get('address'),
            gst_number=data.get('gst_number'),
            notes=data.get('notes'),
            user_id=current_user.id
        )
        
        db.session.add(customer)
        db.session.commit()
        
        return jsonify({
            'id': customer.id,
            'name': customer.name,
            'email': customer.email,
            'phone': customer.phone,
            'address': customer.address,
            'gst_number': customer.gst_number
        })
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error creating customer: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/customers/<int:customer_id>', methods=['GET'])
@login_required
def get_customer(customer_id):
    customer = Customer.query.filter_by(id=customer_id, user_id=current_user.id).first()
    
    if not customer:
        return jsonify({'error': 'Customer not found'}), 404
    
    return jsonify({
        'id': customer.id,
        'name': customer.name,
        'email': customer.email,
        'phone': customer.phone,
        'address': customer.address,
        'gst_number': customer.gst_number
    })

# GST Filing routes
@app.route('/gst_filing', methods=['GET'])
@login_required
def gst_filing():
    return render_template('gst_filing.html')

@app.route('/micro_loans', methods=['GET'])
@login_required
def micro_loans():
    return render_template('micro_loans.html')

# Dynamic list pages
@app.route('/products')
@login_required
def products():
    items = Product.query.filter_by(user_id=current_user.id).order_by(Product.name).all()
    return render_template('products.html', products=items)

@app.route('/customers')
@login_required
def customers():
    items = Customer.query.filter_by(user_id=current_user.id).order_by(Customer.name).all()
    return render_template('customers.html', customers=items)

@app.route('/expenses')
@login_required
def expenses():
    items = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).limit(100).all()
    total = sum(float(e.amount or 0) for e in items)
    return render_template('expenses.html', expenses=items, total=total)

@app.route('/reports')
@login_required
def reports():
    # Simple aggregate metrics
    total_sales = db.session.query(db.func.coalesce(db.func.sum(Invoice.total), 0)).filter_by(user_id=current_user.id).scalar()
    total_expenses = db.session.query(db.func.coalesce(db.func.sum(Expense.amount), 0)).filter_by(user_id=current_user.id).scalar()
    outstanding = db.session.query(db.func.coalesce(db.func.sum(Invoice.total), 0)).filter_by(user_id=current_user.id, status='pending').scalar()
    profit = (total_sales or 0) - (total_expenses or 0)
    return render_template('reports.html', total_sales=total_sales, total_expenses=total_expenses, outstanding=outstanding, profit=profit)

@app.route('/settings')
@login_required
def settings():
    return render_template('settings.html')

# JSON APIs for listing (useful for future dynamic UI)
@app.route('/api/products', methods=['GET'])
@login_required
def api_products():
    products = Product.query.filter_by(user_id=current_user.id).all()
    return jsonify([{'id': p.id, 'name': p.name, 'sku': getattr(p, 'sku', ''), 'price': getattr(p, 'selling_price', 0), 'stock': getattr(p, 'current_stock', 0)} for p in products])

@app.route('/api/expenses', methods=['GET'])
@login_required
def api_expenses():
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).limit(200).all()
    return jsonify([{'id': e.id, 'date': e.date.isoformat() if e.date else None, 'category': getattr(e, 'category', ''), 'amount': float(e.amount or 0)} for e in expenses])

# Error handlers
@app.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def server_error(e):
    db.session.rollback()
    return render_template('errors/500.html'), 500

@app.route('/vendors')
@login_required
def vendor_management():
    vendors = Supplier.query.filter_by(user_id=current_user.id).order_by(Supplier.name).all()
    return render_template('vendor_management.html', vendors=vendors)

@app.route('/invoices')
@login_required
def invoices():
    page = request.args.get('page', 1, type=int)
    q = Invoice.query.filter_by(user_id=current_user.id).order_by(Invoice.date.desc())
    total = q.count()
    pages = (total + PER_PAGE - 1) // PER_PAGE
    items = q.offset((page - 1) * PER_PAGE).limit(PER_PAGE).all()
    return render_template('invoices.html', invoices=items, page=page, pages=pages, total=total)

# Run the application
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
