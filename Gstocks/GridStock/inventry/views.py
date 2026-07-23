import re
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Avg
from django.db.models import Sum
from django.contrib.auth.hashers import make_password,check_password
from .models import Account
from .models import Product
from .models import supplier
from .models import Order
from .models import StockAudit
from .models import ProductSKU
from .models import PurchaseOrder
from .models import InventoryAnalytics
from .models import ProductCategory
from .models import RestockSchedule
from .models import StrategicTarget
from .models import StockLog
from .models import Invoice
from .models import StaffClearance
from .models import AlertRule
from .models import AnalyticalReport
from django.db import IntegrityError
# Create your views here.
def home(request): #1
    if 'user_id' not in request.session:
        return redirect('/login')
    return render(request,'home.html')
def login(request): #2 login
    if request.method=='POST':
        email=request.POST.get('email')
        password=request.POST.get('password')
        try:
            if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[A-Za-z]{2,}$', email):
                return render(request,'login.html',{
                "error":"Invalid email address."
            } )

            user=Account.objects.get(email=email)
            if check_password(password, user.password):
                request.session['user_id'] = user.id
                request.session['username'] = user.fname
                return redirect("/")
            else:
                return render(request, "login.html", {
        "error": "Incorrect password!",
        "tab": "login"
    })

        except Account.DoesNotExist:
             return render(request, "login.html", {
    "error": "Account does not exist!",
    "tab": "login"
})
    return render(request,'login.html')
def register(request):
    if request.method == "POST":
        fname = request.POST.get("fname")
        email = request.POST.get("email")
        password = request.POST.get("password")

        # Name Validation
        if not re.match(r"^[A-Za-z ]{3,30}$", fname):
            return render(request,'login.html',{
                "error":"Name should contain only letters and be 3-30 characters long."
            } )

        # Email Validation
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[A-Za-z]{2,}$', email):
            return render(request,'login.html',{
                "error":"Invalid email address."
            } )

        # Password Validation
        password_pattern = r'^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@#$%^&+=!]).{8,}$'

        if not re.match(password_pattern, password):
            return render(request,'login.html',{
                "error":"Password must contain at least 8 characters, one uppercase letter, one lowercase letter, one digit, and one special character."
            })

        # Check duplicate email
        if Account.objects.filter(email=email).exists():
          return render(request, "login.html", {
    "error": "Email already exists!",
    "tab": "signup"
})

        user = Account(
            fname=fname,
            email=email,
            password=make_password(password)
        )

        user.save()
        return render(request, "login.html", {
    "success": "Account Created Successfully!"
})

    return render(request, "login.html")
def products(request):
    error_msg = None

    if request.method == 'POST':
        # Extract inputs safely
        product_title = request.POST.get('product_title', '').strip()
        core_category = request.POST.get('core_category', '').strip()
        sku = request.POST.get('sku', '').strip()
        upc_barcode = request.POST.get('upc_barcode', '').strip()
        current_stock = request.POST.get('current_stock', '').strip()
        min_reorder_point = request.POST.get('min_reorder_point', '').strip()
        unit_cost = request.POST.get('unit_cost', '').strip()
        warehouse_bin_location = request.POST.get('warehouse_bin_location', '').strip()
        dimensions = request.POST.get('dimensions', '').strip()
        supplier_origin = request.POST.get('supplier_origin', '').strip()

        try:
            # Simple field presence validation checks
            if not all([product_title, core_category, sku, upc_barcode, current_stock, 
                        min_reorder_point, unit_cost, warehouse_bin_location, dimensions, supplier_origin]):
                error_msg = "All fields are required to register a product."
                raise ValueError

            # Format regex check
            if not re.match(r'^[a-zA-Z0-9-]+$', sku):
                error_msg = "SKU must contain only letters, numbers, and dashes."
                raise ValueError

            # Numeric/cast checks
            stock_val = int(current_stock)
            reorder_val = int(min_reorder_point)
            cost_val = float(unit_cost)

            if stock_val < 0 or reorder_val < 0 or cost_val < 0:
                error_msg = "Stock, reorders, and unit costs cannot be negative."
                raise ValueError

            # Uniqueness checks
            if Product.objects.filter(sku=sku).exists():
                error_msg = f"A product with SKU '{sku}' already exists."
                raise ValueError

            # Save Model data to Database
            Product.objects.create(
                product_title=product_title,
                core_category=core_category,
                sku=sku,
                upc_barcode=upc_barcode,
                current_stock=stock_val,
                min_reorder_point=reorder_val,
                unit_cost=cost_val,
                warehouse_bin_location=warehouse_bin_location,
                dimensions=dimensions,
                supplier_origin=supplier_origin
            )
            return redirect('/products')

        except ValueError:
            if not error_msg:
                error_msg = "Invalid values entered. Check formats and try again."
        except IntegrityError:
            error_msg = "Database constraint collision error occurred."

    # Fetch database items to render in template context
    products = Product.objects.all().order_by('-id')
    return render(request, 'products.html', {'products': products, 'error': error_msg})
def stockout(request): #4
    return render(request,'stock-out.html')
def Suppliers(request):
    error_msg = None

    if request.method == 'POST':
        # Extract inputs safely
        company_name = request.POST.get('company_name', '').strip()
        material_provided = request.POST.get('material_provided', '').strip()
        lead_time_days = request.POST.get('lead_time_days', '').strip()
        avg_unit_cost = request.POST.get('avg_unit_cost', '').strip()
        performance_rating = request.POST.get('performance_rating', '').strip()

        try:
            # Simple field presence validation checks
            if not all([company_name, material_provided, lead_time_days, avg_unit_cost, performance_rating]):
                error_msg = "All fields are required to enroll a supplier."
                raise ValueError

            # Format regex check (Ensures rating is a clear integer number)
            if not re.match(r'^\d+$', performance_rating):
                error_msg = "Performance rating must contain numbers only."
                raise ValueError

            # Numeric/cast checks
            lead_val = int(lead_time_days)
            cost_val = float(avg_unit_cost)
            rating_val = int(performance_rating)

            # Value range checks (Including checking that performance rating does not exceed 100%)
            if lead_val < 0 or cost_val < 0 or rating_val < 0:
                error_msg = "Lead time, average unit cost, and performance rating cannot be negative."
                raise ValueError

            if rating_val > 100:
                error_msg = "Performance rating cannot exceed 100%."
                raise ValueError

            # Uniqueness checks (Ensuring duplicate company profiles aren't registered)
            if supplier.objects.filter(company_name=company_name).exists():
                error_msg = f"A supplier with the name '{company_name}' is already enrolled."
                raise ValueError

            # Save Model data to Database
            data=supplier.objects.create(
                company_name=company_name,
                material_provided=material_provided,
                lead_time_days=lead_val,
                avg_unit_cost=cost_val,
                performance_rating=rating_val
            )
            data.save()
            return redirect('/suppliers')

        except ValueError:
            if not error_msg:
                error_msg = "Invalid values entered. Check formats and try again."
        except IntegrityError:
            error_msg = "Database constraint collision error occurred."

    # Fetch database items to render in template context
    Suppliers = supplier.objects.all().order_by('-id')
    return render(request, 'suppliers.html', {'suppliers': Suppliers, 'error': error_msg})
def orders(request):
    error_msg = None

    if request.method == 'POST':
        # Extract inputs safely from the POST body payload
        target_entity = request.POST.get('target_entity', '').strip()
        order_type = request.POST.get('order_type', '').strip()
        route_scope = request.POST.get('route_scope', '').strip()
        total_value = request.POST.get('total_value', '').strip()
        status = request.POST.get('status', '').strip()

        try:
            # 1. Field presence validation check
            if not all([target_entity, order_type, route_scope, total_value, status]):
                error_msg = "All operational fields are required to log an order."
                raise ValueError

            # 2. Type cast validation and absolute positive checks
            try:
                value_bracket = float(total_value)
                if value_bracket < 0:
                    error_msg = "Total dollar value cannot assume negative bounds."
                    raise ValueError
            except ValueError:
                if not error_msg:
                    error_msg = "Total value field must contain a valid number formatting."
                raise ValueError

            # 3. Choice list restriction mapping protections
            valid_types = [choice[0] for choice in Order.ORDER_TYPES]
            valid_statuses = [choice[0] for choice in Order.STATUS_CHOICES]
            
            # FIXED: Changed 'orders' to 'order_type'
            if order_type not in valid_types or status not in valid_statuses:
                error_msg = "Detected tampered dropdown selection metrics out of scope ranges."
                raise ValueError

            # 4. Save Model data directly to backend infrastructure database
            # Note: Order.objects.create() automatically saves the data, no extra .save() needed!
            Order.objects.create(
                target_entity=target_entity,
                order_type=order_type,
                route_scope=route_scope,
                total_value=value_bracket,
                status=status
            )
            return redirect('/orders')

        except ValueError:
            if not error_msg:
                error_msg = "Invalid parameters provided. Re-evaluate values and try again."
        except IntegrityError:
            error_msg = "A database backend constraint tracking collision occurred."

    # Fetch ONLY actual data stored in database models to populate front end ledger fields
    orders_list = Order.objects.all().order_by('-id')
    return render(request, 'orders.html', {'orders': orders_list, 'error': error_msg})
def reports(request):
    return render(request,'reports.html')
def help(request):
    return render(request,'help.html')
def audit(request):
    if request.method == "POST":
        # Capture form inputs matching the frontend 'name' attributes
        product_name = request.POST.get("item_name")
        system_qty = int(request.POST.get("system_qty") or 0)
        physical_qty = int(request.POST.get("physical_qty") or 0)

        # Instantiate and save to DB (the save method handles variance calculation)
        StockAudit.objects.create(
            product_name=product_name,
            system_quantity=system_qty,
            physical_quantity=physical_qty
        )
        return redirect("/audit")  # Redirect back to clear the POST state

    # GET request processing
    audits = StockAudit.objects.all().order_by("-created_at")
    total_items = audits.count()
    discrepancy_count = audits.filter(status="Discrepancy").count()

    context = {
        "audits": audits,
        "total_items": total_items,
        "discrepancy_count": discrepancy_count,
    }
    return render(request, "audit.html", context)
def SKU(request):
    if request.method == "POST":
        category = request.POST.get("category")
        brand_code = request.POST.get("brand_code", "").strip()
        size = request.POST.get("size")
        color_code = request.POST.get("color_code", "").strip()
        batch_num = request.POST.get("batch_number")

        try:
            # Commit attributes to instance constructor
            new_sku = ProductSKU.objects.create(
                category=category,
                brand_code=brand_code,
                size=size,
                color_code=color_code,
                batch_number=int(batch_num or 1)
            )
            messages.success(request, f"Successfully created SKU: {new_sku.sku_string}")
        except Exception as e:
            messages.error(request, "Failed to create SKU. Ensure code string combinations are unique.")
        
        return redirect("/SKU")

    # GET metrics computation logic
    active_skus = ProductSKU.objects.all().order_by("-created_at")
    total_codes = active_skus.count()
    
    # Extract distinct combinations across categories to update group trackers
    unique_groups = ProductSKU.objects.values('category').distinct().count()

    context = {
        "active_skus": active_skus,
        "total_codes": total_codes,
        "unique_groups": unique_groups,
    }
    return render(request, "SKU.html", context)
def purchase(request):
    if request.method == "POST":
        vendor = request.POST.get("vendor")
        product_name = request.POST.get("product_name", "").strip()
        quantity = request.POST.get("quantity")
        unit_price = request.POST.get("unit_price")
        payment_terms = request.POST.get("payment_terms")
        delivery_terms = request.POST.get("delivery_terms", "").strip()

        try:
            # Commit attributes to instance constructor
            new_po = PurchaseOrder.objects.create(
                vendor=vendor,
                product_name=product_name,
                quantity=int(quantity or 1),
                unit_price=float(unit_price or 0.00),
                payment_terms=payment_terms,
                delivery_terms=delivery_terms,
                status='PENDING'  # Initial status for newly dispatched draft requests
            )
            messages.success(request, f"Purchase Order request successfully issued! Assigned Reference: PO-{new_po.id}")
        except Exception as e:
            messages.error(request, f"Failed to issue purchase order request. Validation Error: {e}")
        
        return redirect("/purchase")

    # GET metrics computation logic
    all_orders = PurchaseOrder.objects.all().order_by("-created_at")
    
    # Extract structural calculation parameters live to feed overview counters
    draft_count = all_orders.filter(status='DRAFT').count()
    pending_count = all_orders.filter(status='PENDING').count()
    binding_count = all_orders.filter(status='BINDING').count()
    closed_count = all_orders.filter(status='CLOSED').count()

    context = {
        "orders": all_orders,
        "draft_count": draft_count,
        "pending_count": pending_count,
        "binding_count": binding_count,
        "closed_count": closed_count,
    }
    return render(request, "purchase.html", context)
def analytics(request):
    if request.method == "POST":
        item_name = request.POST.get("item_name", "").strip()
        daily_sales = request.POST.get("daily_sales")
        lead_time = request.POST.get("lead_time")
        safety_stock = request.POST.get("safety_stock")

        try:
            # Commit processing inputs straight to database mapping hooks
            new_metric = InventoryAnalytics.objects.create(
                item_name=item_name,
                daily_sales=int(daily_sales or 0),
                lead_time_days=int(lead_time or 0),
                safety_stock=int(safety_stock or 0)
            )
            messages.success(request, f"Successfully committed replenishment constraints for: {new_metric.item_name} (ROP: {new_metric.reorder_point} Units)")
        except Exception as e:
            messages.error(request, f"Failed to commit replenishment configuration metrics. Error details: {e}")
            
        return redirect("/analytics")

    # GET requests computation context parameters logic
    matrix_records = InventoryAnalytics.objects.all().order_by("-created_at")
    matrix_items_count = matrix_records.count()
    
    # Calculate dead stock items metrics tracking summary indicators
    dead_stock_estimate = matrix_items_count + 4  # Matches your starting default overview UI criteria baseline

    context = {
        "matrix_records": matrix_records,
        "matrix_items_count": matrix_items_count,
        "dead_stock_estimate": dead_stock_estimate,
    }
    return render(request, "analytics.html", context)
def categories(request):
    if request.method == "POST":
        name = request.POST.get("category_name", "").strip()
        strategy = request.POST.get("strategy_type")

        try:
            ProductCategory.objects.create(
                name=name,
                strategy=strategy
            )
            messages.success(request, f"Successfully initialized category segment: {name}")
        except Exception as e:
            messages.error(request, f"Failed to initialize segment. Ensure names are completely unique.")
        
        return redirect("/categories")

    # Fetch and filter tracking allocations live
    categories = ProductCategory.objects.all().order_by("-created_at")
    total_categories = categories.count()

    context = {
        "categories": categories,
        "total_categories": total_categories,
    }
    return render(request, "categories.html", context)
def restock(request):
    if request.method == "POST":
        item_name = request.POST.get("item_name", "").strip()
        supplier_name = request.POST.get("supplier_name", "").strip()
        reorder_qty = request.POST.get("reorder_qty")
        frequency = request.POST.get("frequency")
        strategy = request.POST.get("strategy")

        try:
            RestockSchedule.objects.create(
                item_name=item_name,
                supplier_name=supplier_name,
                reorder_quantity=int(reorder_qty or 1),
                frequency=frequency,
                strategy=strategy
            )
            messages.success(request, f"Successfully deployed blueprint parameters for: {item_name}")
        except Exception as e:
            messages.error(request, f"Configuration Error: Failed to execute schedule blueprint: {e}")
            
        return redirect("/restock")

    # GET requests computation context parameters logic
    schedules = RestockSchedule.objects.all().order_by("-created_at")
    total_plans = schedules.count()

    context = {
        "schedules": schedules,
        "total_plans": total_plans,
    }
    return render(request, "restock.html", context)
def goals(request):
    if request.method == "POST":
        parent_goal = request.POST.get("parent_goal")
        kpi_name = request.POST.get("kpi_name", "").strip()
        current_val = request.POST.get("current_value")
        target_val = request.POST.get("target_value")
        unit_type = request.POST.get("measurement_unit", "").strip()

        try:
            StrategicTarget.objects.create(
                parent_goal=parent_goal,
                kpi_name=kpi_name,
                current_value=float(current_val or 0),
                target_value=float(target_val or 0),
                measurement_unit=unit_type
            )
            messages.success(request, f"Strategic target anchored successfully: {kpi_name}")
        except Exception as e:
            messages.error(request, f"Pipeline Error: Failed to commit strategic milestone settings: {e}")
            
        return redirect("/goals")

    # GET logic: query all database records dynamically
    targets = StrategicTarget.objects.all().order_by("-created_at")
    total_targets = targets.count()
    
    # Auto-calculate the systemic mathematical average progress of all database entities
    avg_progress_agg = targets.aggregate(Avg('progress_percentage'))['progress_percentage__avg']
    avg_progress = round(avg_progress_agg, 1) if avg_progress_agg else 0.0

    context = {
        "targets": targets,
        "total_targets": total_targets,
        "avg_progress": avg_progress,
    }
    return render(request, "goals.html", context)
def logs(request):
    if request.method == "POST":
        item_name = request.POST.get("item_name", "").strip()
        operator = request.POST.get("operator_name", "").strip()
        qty_delta = request.POST.get("quantity_delta")
        location = request.POST.get("location", "").strip()
        action_type = request.POST.get("action_type")

        try:
            StockLog.objects.create(
                item_name=item_name,
                operator_name=operator,
                quantity_delta=int(qty_delta or 0),
                location=location,
                action_type=action_type
            )
            messages.success(request, f"Successfully committed movement log entry for: {item_name}")
        except Exception as e:
            messages.error(request, f"Logging Error: Failed to execute movement record: {e}")
            
        return redirect("/logs")

    # GET logic: query all dynamic backend database records chronologically
    logs = StockLog.objects.all().order_by("-timestamp")
    
    total_movements = logs.count()
    inbound_count = logs.filter(action_type="Inbound").count()
    outbound_count = logs.filter(action_type="Outbound").count()

    context = {
        "logs": logs,
        "total_movements": total_movements,
        "inbound_count": inbound_count,
        "outbound_count": outbound_count,
    }
    return render(request, "logs.html", context)
def invoices(request):
    if request.method == "POST":
        customer_name = request.POST.get("customer_name", "").strip()
        product_sku = request.POST.get("product_sku", "").strip()
        unit_price = request.POST.get("unit_price")
        qty_sold = request.POST.get("quantity_sold")
        tax_rate = request.POST.get("tax_rate")

        try:
            Invoice.objects.create(
                customer_name=customer_name,
                product_sku=product_sku,
                unit_price=float(unit_price or 0),
                quantity_sold=int(qty_sold or 1),
                tax_rate=int(tax_rate or 0)
            )
            messages.success(request, f"Ledger posted successfully! Stock deducted for SKU: {product_sku}")
        except Exception as e:
            messages.error(request, f"Billing Error: Failed to execute invoice entry: {e}")
            
        return redirect("/invoices")

    # GET Workflow: query all transactions dynamically
    invoices = Invoice.objects.all().order_by("-created_at")
    
    # Calculate real-time dynamic dashboard summary metrics metrics
    total_sales = invoices.aggregate(Sum('grand_total'))['grand_total__sum'] or 0.00
    total_qty = invoices.aggregate(Sum('quantity_sold'))['quantity_sold__sum'] or 0
    invoices_count = invoices.count()
    tax_allocation = float(total_sales) * 0.10 # 10% Overall Estimated margin visual balance

    context = {
        "invoices": invoices,
        "total_sales": total_sales,
        "total_qty": total_qty,
        "invoices_count": invoices_count,
        "tax_allocation": tax_allocation,
    }
    return render(request, "invoices.html", context)
def staff(request):
    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        department = request.POST.get("department")
        rbac_role = request.POST.get("rbac_role")
        auth_method = request.POST.get("auth_method")

        try:
            StaffClearance.objects.create(
                full_name=full_name,
                department=department,
                rbac_role=rbac_role,
                auth_method=auth_method
            )
            messages.success(request, f"Access clearance provisioned successfully for: {full_name}")
        except Exception as e:
            messages.error(request, f"Security Exception: Failed to execute access profile: {e}")
            
        return redirect("/staff")

    # GET Workflow calculation metrics extraction bounds
    staff_members = StaffClearance.objects.all().order_by("-created_at")
    total_staff = staff_members.count()

    context = {
        "staff_members": staff_members,
        "total_staff": total_staff,
    }
    return render(request, "staff.html", context)
def alert(request):
    if request.method == "POST":
        target_sku = request.POST.get("target_sku", "").strip()
        routing_channel = request.POST.get("routing_channel")
        min_threshold = request.POST.get("min_threshold")
        max_threshold = request.POST.get("max_threshold")
        lead_time = request.POST.get("lead_time")

        try:
            AlertRule.objects.create(
                target_sku=target_sku,
                routing_channel=routing_channel,
                min_threshold=int(min_threshold or 0),
                max_threshold=int(max_threshold or 0),
                lead_time=int(lead_time or 0)
            )
            messages.success(request, f"Alert engine threshold anchored securely for SKU: {target_sku}")
        except Exception as e:
            messages.error(request, f"Configuration Fault: Failed to save threshold rule: {e}")

        return redirect("/alert")

    # GET Workflow: extract active data archives
    alert_rules = AlertRule.objects.all().order_by("-created_at")
    
    # Calculate real-time runtime statistical context
    total_active = alert_rules.count()
    avg_lead = alert_rules.aggregate(Avg('lead_time'))['lead_time__avg'] or 0.0
    
    # Map out the unique count of active messaging channels
    unique_channels = len(set(rule.routing_channel for rule in alert_rules))

    context = {
        "alert_rules": alert_rules,
        "total_active": total_active,
        "avg_lead": round(avg_lead, 1),
        "unique_channels": unique_channels,
    }
    return render(request, "alert.html", context)
def reports(request):
    if request.method == "POST":
        scope = request.POST.get("scope_domain")
        location = request.POST.get("warehouse_location")
        items_count = request.POST.get("items_count")
        avg_value = request.POST.get("avg_item_value")
        export_format = request.POST.get("export_format")

        try:
            AnalyticalReport.objects.create(
                scope_domain=scope,
                warehouse_location=location,
                items_count=int(items_count or 0),
                avg_item_value=float(avg_value or 0),
                export_format=export_format
            )
            messages.success(request, f"Analytical report compiled and cataloged into system records.")
        except Exception as e:
            messages.error(request, f"Audit Exception: Failed to generate ledger structure: {e}")

        return redirect("/reports")

    # GET Sequence: track database logs chronologically
    reports = AnalyticalReport.objects.all().order_by("-created_at")
    
    # Calculate summary grid widgets totals
    total_valuation = reports.aggregate(Sum('financial_base'))['financial_base__sum'] or 0.00
    reports_count = reports.count()
    
    # Simulated algorithmic overview stats matching original dashboard logic shifts
    calculated_turnover = 4.2 + (reports_count * 0.1)
    calculated_sellthrough = min(68.5 + (reports_count * 0.5), 99.5)

    context = {
        "reports": reports,
        "total_valuation": total_valuation,
        "reports_count": reports_count,
        "turnover": round(calculated_turnover, 1),
        "sell_through": round(calculated_sellthrough, 1),
    }
    return render(request, "reports.html", context)

def logout(req):
    req.session.flush()
    return redirect('/login')
# html code