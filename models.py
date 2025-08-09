"""
VyaparOS Database Models
"""
from flask_login import UserMixin
from datetime import datetime
from sqlalchemy.ext.declarative import declared_attr
from sqlalchemy import Column, Integer, String, Float, Text, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship

# Initialize db variable to avoid circular imports
db = None

def init_db(app_db):
    """Initialize the database object from app.py"""
    global db
    db = app_db

# Define model classes without SQLAlchemy dependencies
class User(UserMixin):
    """User model for authentication and business owner information"""
    @declared_attr
    def __tablename__(cls):
        return "users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String(200), nullable=False)
    business_name = Column(String(100), nullable=False)
    preferred_language = Column(String(10), default='en')
    gst_number = Column(String(15))
    address = Column(Text)
    phone_number = Column(String(15))
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    # Relationships
    @declared_attr
    def customers(cls):
        return relationship('Customer', backref='owner', lazy=True, 
                          cascade="all, delete-orphan")
    
    @declared_attr
    def products(cls):
        return relationship('Product', backref='owner', lazy=True, 
                          cascade="all, delete-orphan")
    
    @declared_attr
    def invoices(cls):
        return relationship('Invoice', backref='owner', lazy=True,
                          cascade="all, delete-orphan")
    
    @declared_attr
    def payments(cls):
        return relationship('Payment', backref='owner', lazy=True,
                          cascade="all, delete-orphan")
    
    @declared_attr
    def expenses(cls):
        return relationship('Expense', backref='owner', lazy=True,
                          cascade="all, delete-orphan")
    
    @declared_attr
    def suppliers(cls):
        return relationship('Supplier', backref='owner', lazy=True,
                          cascade="all, delete-orphan")
                          
    @declared_attr
    def purchase_orders(cls):
        return relationship('PurchaseOrder', backref='owner', lazy=True,
                          cascade="all, delete-orphan")
                          
    @declared_attr
    def transactions(cls):
        return relationship('Transaction', backref='owner', lazy=True,
                          cascade="all, delete-orphan")

    def __repr__(self):
        return f'<User {self.username}>'

class Customer:
    """Customer model for storing customer information"""
    @declared_attr
    def __tablename__(cls):
        return "customers"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100))
    phone = Column(String(20))
    address = Column(Text)
    gstin = Column(String(15))  # GST Identification Number
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    @declared_attr
    def user_id(cls):
        return Column(Integer, ForeignKey('users.id'), nullable=False)
    
    @declared_attr
    def invoices(cls):
        return relationship('Invoice', backref='customer', lazy=True,
                          cascade="all, delete-orphan")
                          
    @declared_attr
    def payments(cls):
        return relationship('Payment', backref='customer', lazy=True)
    
    def __repr__(self):
        return f'<Customer {self.name}>'

class Product:
    """Product model for inventory management"""
    @declared_attr
    def __tablename__(cls):
        return "products"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    sku = Column(String(50))  # Stock Keeping Unit
    hsn_code = Column(String(50))  # Harmonized System Nomenclature code for GST
    purchase_price = Column(Float, nullable=False)
    selling_price = Column(Float, nullable=False)
    gst_percentage = Column(Float, default=18.0)  # GST percentage
    current_stock = Column(Integer, default=0)
    reorder_level = Column(Integer, default=5)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    @declared_attr
    def user_id(cls):
        return Column(Integer, ForeignKey('users.id'), nullable=False)
    
    @declared_attr
    def invoice_items(cls):
        return relationship('InvoiceItem', backref='product', lazy=True)
        
    @declared_attr
    def purchase_order_items(cls):
        return relationship('PurchaseOrderItem', backref='product', lazy=True)
    
    def __repr__(self):
        return f'<Product {self.name}>'

class Invoice:
    """Invoice model for billing customers"""
    @declared_attr
    def __tablename__(cls):
        return "invoices"
    
    id = Column(Integer, primary_key=True)
    invoice_number = Column(String(50), nullable=False)
    date = Column(DateTime, default=datetime.utcnow)
    due_date = Column(DateTime)
    status = Column(Enum('draft', 'pending', 'paid', 'cancelled', name='invoice_status'), default='draft')
    subtotal = Column(Float, default=0.0)
    tax_amount = Column(Float, default=0.0)
    discount = Column(Float, default=0.0)
    total = Column(Float, default=0.0)
    notes = Column(Text)
    terms = Column(Text)
    
    @declared_attr
    def user_id(cls):
        return Column(Integer, ForeignKey('users.id'), nullable=False)
    
    @declared_attr
    def customer_id(cls):
        return Column(Integer, ForeignKey('customers.id'), nullable=False)
    
    @declared_attr
    def items(cls):
        return relationship('InvoiceItem', backref='invoice', lazy=True, 
                          cascade="all, delete-orphan")
    
    @declared_attr
    def payments(cls):
        return relationship('Payment', backref='invoice', lazy=True,
                          cascade="all, delete-orphan")
    
    def __repr__(self):
        return f'<Invoice {self.invoice_number}>'

class InvoiceItem:
    """Items within an invoice"""
    @declared_attr
    def __tablename__(cls):
        return "invoice_items"
    
    id = Column(Integer, primary_key=True)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    tax_rate = Column(Float)
    tax_amount = Column(Float)
    discount = Column(Float, default=0.0)
    total = Column(Float)
    description = Column(Text)
    
    @declared_attr
    def invoice_id(cls):
        return Column(Integer, ForeignKey('invoices.id'), nullable=False)
    
    @declared_attr
    def product_id(cls):
        return Column(Integer, ForeignKey('products.id'))
    
    def __repr__(self):
        return f'<InvoiceItem {self.id}>'

class Payment:
    """Payment records for invoices"""
    @declared_attr
    def __tablename__(cls):
        return "payments"
    
    id = Column(Integer, primary_key=True)
    amount = Column(Float, nullable=False)
    date = Column(DateTime, default=datetime.utcnow)
    method = Column(Enum('cash', 'upi', 'bank_transfer', 'check', 'credit_card', name='payment_method'), nullable=False)
    reference = Column(String(100))  # Transaction reference, UPI ID, check number, etc.
    notes = Column(Text)
    
    @declared_attr
    def user_id(cls):
        return Column(Integer, ForeignKey('users.id'), nullable=False)
    
    @declared_attr
    def invoice_id(cls):
        return Column(Integer, ForeignKey('invoices.id'), nullable=False)
        
    @declared_attr
    def customer_id(cls):
        return Column(Integer, ForeignKey('customers.id'))
    
    def __repr__(self):
        return f'<Payment {self.amount}>'

class Expense:
    """Business expenses tracking"""
    @declared_attr
    def __tablename__(cls):
        return "expenses"
    
    id = Column(Integer, primary_key=True)
    amount = Column(Float, nullable=False)
    date = Column(DateTime, default=datetime.utcnow)
    category = Column(String(50), nullable=False)
    description = Column(Text)
    is_recurring = Column(Boolean, default=False)
    is_gst_eligible = Column(Boolean, default=True)  # Input tax credit eligibility
    gst_amount = Column(Float, default=0.0)
    receipt_image = Column(String(255))  # Path to receipt image
    
    @declared_attr
    def user_id(cls):
        return Column(Integer, ForeignKey('users.id'), nullable=False)
    
    @declared_attr
    def supplier_id(cls):
        return Column(Integer, ForeignKey('suppliers.id'))
    
    def __repr__(self):
        return f'<Expense {self.amount}>'

class Supplier:
    """Suppliers and vendors for the business"""
    @declared_attr
    def __tablename__(cls):
        return "suppliers"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    contact_person = Column(String(100))
    email = Column(String(100))
    phone = Column(String(20))
    address = Column(Text)
    gstin = Column(String(15))  # GST Identification Number
    notes = Column(Text)
    payment_terms = Column(String(100))  # Net 30, etc.
    credit_limit = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    @declared_attr
    def user_id(cls):
        return Column(Integer, ForeignKey('users.id'), nullable=False)
    
    @declared_attr
    def expenses(cls):
        return relationship('Expense', backref='supplier', lazy=True)
    
    @declared_attr
    def purchase_orders(cls):
        return relationship('PurchaseOrder', backref='supplier', lazy=True,
                          cascade="all, delete-orphan")
    
    def __repr__(self):
        return f'<Supplier {self.name}>'

class PurchaseOrder:
    """Purchase orders to suppliers"""
    @declared_attr
    def __tablename__(cls):
        return "purchase_orders"
    
    id = Column(Integer, primary_key=True)
    po_number = Column(String(50), nullable=False)
    date = Column(DateTime, default=datetime.utcnow)
    expected_delivery = Column(DateTime)
    status = Column(Enum('draft', 'sent', 'received', 'cancelled', name='po_status'), default='draft')
    subtotal = Column(Float, default=0.0)
    tax_amount = Column(Float, default=0.0)
    total = Column(Float, default=0.0)
    notes = Column(Text)
    
    @declared_attr
    def user_id(cls):
        return Column(Integer, ForeignKey('users.id'), nullable=False)
    
    @declared_attr
    def supplier_id(cls):
        return Column(Integer, ForeignKey('suppliers.id'), nullable=False)
    
    @declared_attr
    def items(cls):
        return relationship('PurchaseOrderItem', backref='purchase_order', lazy=True, 
                          cascade="all, delete-orphan")
    
    def __repr__(self):
        return f'<PurchaseOrder {self.po_number}>'

class PurchaseOrderItem:
    """Items within a purchase order"""
    @declared_attr
    def __tablename__(cls):
        return "purchase_order_items"
    
    id = Column(Integer, primary_key=True)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    tax_rate = Column(Float)
    tax_amount = Column(Float)
    total = Column(Float)
    description = Column(Text)
    
    @declared_attr
    def purchase_order_id(cls):
        return Column(Integer, ForeignKey('purchase_orders.id'), nullable=False)
    
    @declared_attr
    def product_id(cls):
        return Column(Integer, ForeignKey('products.id'))
    
    def __repr__(self):
        return f'<PurchaseOrderItem {self.id}>'

class Transaction:
    """General financial transactions for reporting and analytics"""
    @declared_attr
    def __tablename__(cls):
        return "transactions"
    
    id = Column(Integer, primary_key=True)
    date = Column(DateTime, default=datetime.utcnow)
    type = Column(Enum('sale', 'purchase', 'expense', 'payment', 'other', name='transaction_type'), nullable=False)
    amount = Column(Float, nullable=False)
    reference = Column(String(100))  # Invoice number, expense ID, etc.
    description = Column(Text)
    category = Column(String(50))
    payment_method = Column(String(20))
    synced = Column(Boolean, default=True)  # For offline mode
    created_at = Column(DateTime, default=datetime.utcnow)
    
    @declared_attr
    def user_id(cls):
        return Column(Integer, ForeignKey('users.id'), nullable=False)
    
    def __repr__(self):
        return f'<Transaction {self.type} {self.amount}>'

class ComplianceReminder:
    """Compliance and regulatory reminders"""
    @declared_attr
    def __tablename__(cls):
        return "compliance_reminders"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)
    description = Column(Text)
    due_date = Column(DateTime, nullable=False)
    status = Column(Enum('pending', 'completed', name='compliance_status'), default='pending')
    category = Column(String(50), nullable=False)  # gst, tds, income_tax, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    
    @declared_attr
    def user_id(cls):
        return Column(Integer, ForeignKey('users.id'), nullable=False)
    
    def __repr__(self):
        return f'<ComplianceReminder {self.title}>'

class DigitalReceipt:
    """Digital receipts and document storage"""
    @declared_attr
    def __tablename__(cls):
        return "digital_receipts"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)
    description = Column(Text)
    file_path = Column(String(200))
    category = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    @declared_attr
    def user_id(cls):
        return Column(Integer, ForeignKey('users.id'), nullable=False)
    
    def __repr__(self):
        return f'<DigitalReceipt {self.title}>'

# Add SQLAlchemy Model class to all models after db initialization
def register_models():
    """Register all models with SQLAlchemy after db is initialized"""
    if db is None:
        return
    
    for cls in [User, Customer, Product, Invoice, InvoiceItem, 
               Payment, Expense, Supplier, PurchaseOrder, PurchaseOrderItem,
               Transaction, ComplianceReminder, DigitalReceipt]:
        # Make each class inherit from db.Model
        globals()[cls.__name__] = type(cls.__name__, (cls, db.Model), {})
