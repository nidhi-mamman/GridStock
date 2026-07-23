import datetime
from django.db import models

# Create your models here.
class Account(models.Model):
    fname=models.CharField(max_length=255)
    email=models.EmailField()
    password=models.CharField(max_length=255)
    def __str__(self):
        return self.fname
    
class Product(models.Model):
    product_title = models.CharField(max_length=255, verbose_name="Product Title")
    core_category = models.CharField(max_length=100, verbose_name="Core Category")
    sku = models.CharField(max_length=100, unique=True, verbose_name="SKU (Stock Keeping Unit)")
    upc_barcode = models.CharField(max_length=100, verbose_name="UPC / Barcode Code")
    current_stock = models.IntegerField(verbose_name="Current On-Hand Stock")
    min_reorder_point = models.IntegerField(verbose_name="Min Reorder Point")
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Unit Cost ($)")
    warehouse_bin_location = models.CharField(max_length=100, verbose_name="Warehouse Bin Location")
    dimensions = models.CharField(max_length=100, verbose_name="Dimensions (LxWxH in cm)")
    supplier_origin = models.CharField(max_length=255, verbose_name="Supplier Origin")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product_title} ({self.sku})"

class supplier(models.Model):
    company_name = models.CharField(max_length=255, verbose_name="Supplier / Company Name")
    material_provided = models.CharField(max_length=255, verbose_name="Key Material Provided")
    lead_time_days = models.IntegerField(verbose_name="Lead Time (Days)")
    avg_unit_cost = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Avg Cost per Unit ($)")
    performance_rating = models.IntegerField(verbose_name="Performance Rating (%)")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.company_name} ({self.material_provided})"
    
class Order(models.Model):
    ORDER_TYPES = [
        ('Sales Order', 'Sales Order (Outbound)'),
        ('Purchase Order', 'Purchase Order (Inbound Restock)'),
        ('Transfer Order', 'Transfer Order (Inter-Warehouse)'),
    ]
    
    STATUS_CHOICES = [
        ('Processing', 'Processing'),
        ('In Transit', 'In Transit'),
        ('Fulfilled', 'Fulfilled'),
    ]

    target_entity = models.CharField(max_length=255, verbose_name="Target Entity / Client / Supplier")
    order_type = models.CharField(max_length=50, choices=ORDER_TYPES, verbose_name="Order Type")
    route_scope = models.CharField(max_length=255, verbose_name="Route / Node Scope")
    total_value = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Total Value ($)")
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, verbose_name="Initial Status")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"#ORD-{self.id} | {self.target_entity} ({self.order_type})"
    
class StockAudit(models.Model):
    product_name = models.CharField(max_length=255, help_text="Target Product Name or SKU")
    system_quantity = models.IntegerField(help_text="Database volume value")
    physical_quantity = models.IntegerField(help_text="Actual count on shelves")
    variance = models.IntegerField(editable=False, help_text="Difference between physical and system quantity")
    status = models.CharField(max_length=50, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Automatically calculate variance and status before saving
        self.variance = self.physical_quantity - self.system_quantity
        if self.variance == 0:
            self.status = "Perfect Match"
        else:
            self.status = "Discrepancy"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product_name} ({self.status})"
    
class ProductSKU(models.Model):
    CATEGORY_CHOICES = [
        ('ELEC', 'Electronics'),
        ('APPR', 'Apparel & Clothing'),
        ('FURN', 'Furniture'),
        ('SPRT', 'Sports Equipment'),
    ]

    SIZE_CHOICES = [
        ('MED', 'Medium'),
        ('SML', 'Small'),
        ('LRG', 'Large'),
        ('OS', 'One Size'),
    ]

    category = models.CharField(max_length=4, choices=CATEGORY_CHOICES)
    brand_code = models.CharField(max_length=3, help_text="Up to 3-character brand indicator")
    size = models.CharField(max_length=3, choices=SIZE_CHOICES)
    color_code = models.CharField(max_length=3, help_text="3-letter color indicator")
    batch_number = models.IntegerField(help_text="Numeric lot target from 1 to 99")
    sku_string = models.CharField(max_length=20, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Format metrics cleanly: pad single digit batches out with leading zero string values
        formatted_batch = f"{self.batch_number:02d}"
        
        # Build uppercase, standardized string key structural map
        self.sku_string = f"{self.category}-{self.brand_code.upper()}-{self.size}-{self.color_code.upper()}-{formatted_batch}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.sku_string

class PurchaseOrder(models.Model):
    STATUS_CHOICES = [
        ('DRAFT', 'Draft Order'),
        ('PENDING', 'Awaiting Vendor Acceptance'),
        ('BINDING', 'Finalized Contract'),
        ('CLOSED', 'Fulfilled Delivery'),
    ]

    PAYMENT_TERMS_CHOICES = [
        ('net30', 'Net 30 Days'),
        ('net60', 'Net 60 Days'),
        ('cod', 'Cash on Delivery'),
    ]

    # In a fully realized system, vendor would link to a separate Vendor model
    VENDOR_CHOICES = [
        ('1', 'Logistics Hub Global'),
        ('2', 'Apex Packaging Corp'),
    ]

    vendor = models.CharField(max_length=50, choices=VENDOR_CHOICES)
    product_name = models.CharField(max_length=255, help_text="Item name or SKU code")
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    payment_terms = models.CharField(max_length=10, choices=PAYMENT_TERMS_CHOICES, default='net30')
    delivery_terms = models.TextField(help_text="Freight arrangements, drop points, timelines")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Automatically calculate the total value of the contract entry
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"PO-{self.id} | {self.get_vendor_display()} - {self.product_name}"

class InventoryAnalytics(models.Model):
    item_name = models.CharField(max_length=255, help_text="Target Item Name or SKU Identifier")
    daily_sales = models.PositiveIntegerField(help_text="Average daily items volume sold")
    lead_time_days = models.PositiveIntegerField(help_text="Supplier turnaround period in days")
    safety_stock = models.PositiveIntegerField(default=0, help_text="Buffer units maintained on shelf")
    reorder_point = models.PositiveIntegerField(editable=False, help_text="Automatically calculated ROP trigger limit")
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Enforce mathematical ROP execution logic
        self.reorder_point = (self.daily_sales * self.lead_time_days) + self.safety_stock
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.item_name} - ROP: {self.reorder_point} Units"

class ProductCategory(models.Model):
    STRATEGY_CHOICES = [
        ('Hierarchical', 'Hierarchical (Parent/Child Relation)'),
        ('Parallel', 'Parallel (Stand-alone Label Group)'),
        ('Raw Materials', 'Raw Materials / Components'),
    ]

    name = models.CharField(max_length=100, unique=True, help_text="Category Group Name")
    strategy = models.CharField(max_length=50, choices=STRATEGY_CHOICES, default='Hierarchical')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.strategy})"

class RestockSchedule(models.Model):
    FREQUENCY_CHOICES = [
        ('Weekly', 'Weekly Cycle'),
        ('Bi-Weekly', 'Bi-Weekly Cycle'),
        ('Monthly', 'Monthly Cycle'),
        ('Threshold', 'Threshold (When Stock < 15%)'),
    ]

    STRATEGY_CHOICES = [
        ('Automated', 'Automated (System Direct)'),
        ('Manual Approval', 'Manual (Requires Admin OK)'),
    ]

    item_name = models.CharField(max_length=255, help_text="Product name or SKU identifier")
    supplier_name = models.CharField(max_length=255, help_text="Supplier Partner Name")
    reorder_quantity = models.PositiveIntegerField(help_text="Volume to order per cycle")
    frequency = models.CharField(max_length=50, choices=FREQUENCY_CHOICES, default='Weekly')
    strategy = models.CharField(max_length=50, choices=STRATEGY_CHOICES, default='Automated')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.item_name} - {self.supplier_name} ({self.frequency})"

class StrategicTarget(models.Model):
    GOAL_CHOICES = [
        ('Ensure Product Availability', 'Ensure Product Availability'),
        ('Maximize Cash Flow', 'Maximize Cash Flow'),
        ('Optimize Storage Cost', 'Optimize Storage Cost'),
        ('Enhance Order Accuracy', 'Enhance Order Accuracy'),
    ]

    parent_goal = models.CharField(max_length=100, choices=GOAL_CHOICES)
    kpi_name = models.CharField(max_length=255, help_text="KPI Objective Target name")
    current_value = models.FloatField(help_text="Current tracking level status value")
    target_value = models.FloatField(help_text="Target objective goal value")
    measurement_unit = models.CharField(max_length=50, help_text="Metric unit name: %, Days, Ratio")
    progress_percentage = models.FloatField(editable=False, default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Prevent division by zero errors cleanly on execution limits
        if self.target_value and self.target_value > 0:
            calculated = (self.current_value / self.target_value) * 100
            self.progress_percentage = min(max(round(calculated, 1), 0.0), 100.0)
        else:
            self.progress_percentage = 0.0
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.kpi_name} ({self.progress_percentage}%)"

class StockLog(models.Model):
    ACTION_CHOICES = [
        ('Inbound', 'Inbound (Stock addition)'),
        ('Outbound', 'Outbound (Stock dispatch)'),
        ('Adjustment', 'Internal Adjustment (Audit fix)'),
    ]

    item_name = models.CharField(max_length=255, help_text="Product name or SKU identifier")
    operator_name = models.CharField(max_length=150, help_text="Designated operator signature")
    quantity_delta = models.IntegerField(help_text="Positive or negative tracking change value")
    location = models.CharField(max_length=255, help_text="Destination or origin source point")
    action_type = models.CharField(max_length=50, choices=ACTION_CHOICES, default='Inbound')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.item_name} ({self.quantity_delta}) by {self.operator_name}"

class Invoice(models.Model):
    TAX_CHOICES = [
        (10, 'VAT / GST (10%)'),
        (5, 'Local Sales (5%)'),
        (0, 'Tax Exempt (0%)'),
    ]

    invoice_id = models.CharField(max_length=50, unique=True, editable=False)
    customer_name = models.CharField(max_length=255)
    product_sku = models.CharField(max_length=100)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity_sold = models.PositiveIntegerField()
    tax_rate = models.IntegerField(choices=TAX_CHOICES, default=10)
    grand_total = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Calculate subtotal and apply the selected percentage tax rate
        subtotal = self.unit_price * self.quantity_sold
        tax_multiplier = 1 + (self.tax_rate / 100)
        self.grand_total = subtotal * decimal.Decimal(tax_multiplier) if hasattr(self, 'decimal') else subtotal * type(self.unit_price)(tax_multiplier)
        
        # Auto-generate chronological unique Invoice IDs if not set
        if not self.invoice_id:
            today = datetime.date.today()
            count = Invoice.objects.filter(created_at__year=today.year).count() + 1
            self.invoice_id = f"#INV-{today.year}-{count:03d}"
            
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.invoice_id} - {self.customer_name}"

class StaffClearance(models.Model):
    DEPARTMENT_CHOICES = [
        ('Logistics', 'Logistics & Receiving'),
        ('Finance', 'Finance & Purchase'),
        ('Sales', 'Retail & Sales Counter'),
        ('Administration', 'System Administration'),
    ]

    ROLE_CHOICES = [
        ('Administrator', 'Administrator (Full Edit + Approval)'),
        ('Manager', 'Manager (Edit + Request Approvals)'),
        ('Operator', 'Operator (View + Modify Inventory Only)'),
        ('Auditor', 'Auditor (Read-Only Records Audit)'),
    ]

    AUTH_CHOICES = [
        ('Biometric + MFA', 'Biometric + 2FA App'),
        ('Single Sign-On', 'SSO Integration'),
        ('Secure Pin', 'Standard Security Token'),
    ]

    full_name = models.CharField(max_length=150)
    department = models.CharField(max_length=100, choices=DEPARTMENT_CHOICES)
    rbac_role = models.CharField(max_length=100, choices=ROLE_CHOICES)
    auth_method = models.CharField(max_length=100, choices=AUTH_CHOICES)
    
    # Auto-calculated architectural metadata metrics fields
    initials = models.CharField(max_length=5, editable=False)
    email = models.EmailField(editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Auto-compute profile matching combinations before writing record updates
        words = self.full_name.split()
        self.initials = "".join([w[0].upper() for w in words if w])[:2] if words else "ST"
        
        sanitized_name = "".join(self.full_name.lower().split())
        self.email = f"{sanitized_name}@stockify.io"
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.full_name} ({self.rbac_role})"

class AlertRule(models.Model):
    CHANNEL_CHOICES = [
        ('Email Alert', 'Email Notification'),
        ('SMS Text', 'SMS Text Alert'),
        ('Dashboard Widget', 'Dashboard In-App Widget'),
        ('All Channels', 'Omni-Channel (All)'),
    ]

    target_sku = models.CharField(max_length=255, help_text="Target Product SKU or inventory category label")
    routing_channel = models.CharField(max_length=100, choices=CHANNEL_CHOICES, default='Email Alert')
    min_threshold = models.PositiveIntegerField(help_text="Low stock alert trigger quantity")
    max_threshold = models.PositiveIntegerField(help_text="Over-stock warnings capacity boundary")
    lead_time = models.PositiveIntegerField(help_text="Estimated vendor shipment transit speed in days")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Rule for {self.target_sku} ({self.routing_channel})"

class AnalyticalReport(models.Model):
    SCOPE_CHOICES = [
        ('Financial Asset Valuation', 'Financial Asset Valuation'),
        ('Stock Velocity & Turnover', 'Stock Velocity & Turnover'),
        ('Dead Stock & Excess Analysis', 'Dead Stock & Excess Analysis'),
        ('Under-Stock & Reorder Audit', 'Under-Stock & Reorder Audit'),
    ]

    LOCATION_CHOICES = [
        ('Central Hub (A1)', 'Central Hub (A1)'),
        ('Eastern Depot (B4)', 'Eastern Depot (B4)'),
        ('West Logistics (C2)', 'West Logistics (C2)'),
    ]

    EXPORT_CHOICES = [
        ('PDF Ledger', 'Structured PDF Ledger'),
        ('Excel CSV Sheet', 'Excel CSV Sheet'),
        ('JSON Data Payload', 'JSON Data Payload'),
    ]

    report_id = models.CharField(max_length=50, unique=True, editable=False)
    scope_domain = models.CharField(max_length=100, choices=SCOPE_CHOICES)
    warehouse_location = models.CharField(max_length=100, choices=LOCATION_CHOICES)
    items_count = models.PositiveIntegerField()
    avg_item_value = models.DecimalField(max_digits=10, decimal_places=2)
    export_format = models.CharField(max_length=50, choices=EXPORT_CHOICES)
    
    # Pre-computed field generated at save runtime
    financial_base = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Auto-compute the financial scope payload
        self.financial_base = self.items_count * self.avg_item_value
        
        # Build incremental structural sequence IDs
        if not self.report_id:
            year = datetime.date.today().year
            count = AnalyticalReport.objects.filter(created_at__year=year).count() + 101
            self.report_id = f"#REP-{year}-{count}"
            
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.report_id} - {self.scope_domain}"