from django.contrib import admin
from inventry.models import Account,Product,supplier,Order,StockAudit,ProductSKU,PurchaseOrder,InventoryAnalytics,ProductCategory,RestockSchedule,StrategicTarget,StockLog,Invoice,StaffClearance,AlertRule,AnalyticalReport
# Register your models here.
admin.site.register(Account)
admin.site.register(Product)
admin.site.register(supplier)
admin.site.register(Order)
admin.site.register(StockAudit)
admin.site.register(ProductSKU)
admin.site.register(PurchaseOrder)
admin.site.register(InventoryAnalytics)
admin.site.register(ProductCategory)
admin.site.register(RestockSchedule)
admin.site.register(StrategicTarget)
admin.site.register(StockLog)
admin.site.register(Invoice)
admin.site.register(StaffClearance)
admin.site.register(AlertRule)
admin.site.register(AnalyticalReport)