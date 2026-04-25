from django.urls import path
from . import views
urlpatterns=[
    path('', views.dashboard, name='dashboard'),
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/add/', views.add_customer, name='add_customer'),
    path('customers/delete/<int:id>/', views.delete_customer, name='delete_customer'),
    path('products/',views.product_list,name='product_list'),
    path('products/<int:pk>/',views.product_detail,name='product_detail'),
    path('create-order/', views.create_order, name='create_order'),
    path('orders/',views.order_list,name='order_list'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),
    path('orders/delete/<int:id>/', views.delete_order, name='delete_order'),
    path('orders/<int:pk>/edit/',views.edit_order,name='edit_order'),
    path('orders/<int:pk>/invoice/', views.download_invoice, name='download_invoice'),
    path('products/add/', views.add_product, name='add_product'),
    path('products/edit/<int:pk>/', views.edit_product, name='edit_product'),
    path('products/delete/<int:pk>/', views.delete_product, name='delete_product'),
]