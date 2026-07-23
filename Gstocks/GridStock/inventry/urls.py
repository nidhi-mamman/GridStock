from django.urls import path
from .import views

urlpatterns = [
    path('', views.home),
    path('login',views.login),
    path('register',views.register),
    path('logout',views.logout,name='logout'),
    path('products',views.products),
    path('stock-out',views.stockout),
    path('suppliers',views.Suppliers),
    path('orders',views.orders),
    path('reports',views.reports),
    path('help',views.help),
    path('audit',views.audit,name='audit'),
    path('SKU',views.SKU,name='skugenerator'),
    path('purchase',views.purchase,name='purchaseorders'),
    path('analytics',views.analytics,name='inventoryanalytics'),
    path('categories',views.categories,name='productcategories'),
    path('restock',views.restock,name='restockschedule'),
    path('goals',views.goals,name='goalstargets'),
    path('logs',views.logs,name='stocklogs'),
    path('invoices',views.invoices,name='invoicespanel'),
    path('staff',views.staff,name='staffclearance'),
    path('alert',views.alert,name='alertsconfiguration'),
    path('reports',views.reports,name='reportsworkspace')
]