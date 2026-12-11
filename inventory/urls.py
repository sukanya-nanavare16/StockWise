
from django.urls import path
from . import views

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('login/', views.user_login, name='user_login'),
    path('register/', views.user_register, name='user_register'),
    path('logout/', views.user_logout, name='user_logout'),


    path('add/', views.add_product, name='add_product'),
    path('edit/<int:product_id>/', views.edit_product, name='edit_product'),
    path('delete/<int:product_id>/', views.delete_product, name='delete_product'),
    path('stock/<int:product_id>/', views.stock_update, name='stock_update'),
path('history/', views.transaction_history, name='transaction_history'),

path('expiry-alerts/', views.expiry_alerts, name='expiry_alerts'),
path('reports/', views.inventory_reports, name='inventory_reports'),
path('download-pdf/', views.download_inventory_pdf, name='download_inventory_pdf'),

path('download-csv/', views.download_inventory_csv, name='download_inventory_csv'),
]