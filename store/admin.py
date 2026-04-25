from django.contrib import admin
from .models import Customer,Product,Order,OrderItem
# Register your models here.
class CustomerAdmin(admin.ModelAdmin):
    list_display=('name','phone','email')
    search_fields=('name','phone')

class ProductAdmin(admin.ModelAdmin):
    list_display=('name','price','stock')
    search_fields=('name',)
    list_filter=('price','stock')

class OrderItemInline(admin.TabularInline): #create inline editing for Orderitems inside Order and show data in table format.
    model=OrderItem #inline is belongs to OrderItem model
    extra=1 #Extra one line for adding product

class OrderAdmin(admin.ModelAdmin):
    list_display=('id','customer','date','total_amount')
    list_filter=('date',)
    search_fields=('customer_name',)
    readonly_fields=('total_amount',)
    inlines=[OrderItemInline]#with this Orderitem can be shown in Order page while creating/editing

admin.site.register(Customer,CustomerAdmin)
admin.site.register(Product,ProductAdmin)
admin.site.register(Order,OrderAdmin)
admin.site.register(OrderItem)

#on_delete=models.CASCADE which means if we delete product all orderitem info related to it also gets deleted.

