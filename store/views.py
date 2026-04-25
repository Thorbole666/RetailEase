from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Order,Customer
from django.db.models import Sum ,Q
from .forms import OrderForm, OrderItemFormSet,CustomerForm,ProductForm
from django.db import transaction
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa

def dashboard(request):
    total_sales=Order.objects.aggregate(
        total=Sum('total_amount')
    )['total'] or 0
    total_customers = Customer.objects.count()
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    recent_orders = Order.objects.all().order_by('-date')[:5]

    context = {
        'total_sales': total_sales,
        'total_customers': total_customers,
        'total_products': total_products,
        'total_orders': total_orders,
        'recent_orders': recent_orders
    }

    return render(request, 'store/dashboard.html', context)

# Customer List + Search
def customer_list(request):

    query = request.GET.get('q')

    if query:
        customers = Customer.objects.filter(
            Q(name__icontains=query) |
            Q(email__icontains=query) |
            Q(phone__icontains=query)
        )
    else:
        customers = Customer.objects.all()

    return render(request, 'store/customer_list.html', {
        'customers': customers
    })


# Add Customer
def add_customer(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('customer_list')
    else:
        form = CustomerForm()
    return render(request,'store/add_customer.html',{
        'form':form
    })
def delete_customer(request, id):
    customer = get_object_or_404(Customer, id=id)
    customer.delete()
    return redirect('customer_list')

# Product List View
def product_list(request):
    products = Product.objects.all()
    return render(request, 'store/product_list.html', {
        'products': products
    })
# Product Detail View
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'store/product_detail.html', {
        'product': product
    })
# Create Order View (Multiple Items)
def create_order(request):
    if request.method == 'POST':
        order_form = OrderForm(request.POST)
        formset = OrderItemFormSet(request.POST)
        if order_form.is_valid() and formset.is_valid():
            # Save Order first
            order = order_form.save()
            # Attach order to formset
            formset.instance = order
            formset.save()
            # Calculate total amount
            order.calculate_total()
            return redirect('order_detail',pk=order.pk)
    else:
        order_form = OrderForm()
        formset = OrderItemFormSet()
    return render(request, 'store/create_order.html', {
        'order_form': order_form,
        'formset': formset
    })

def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'store/order_detail.html', {
        'order': order
    })

def order_list(request):
    orders=Order.objects.all()
    return render(request,'store/order_list.html',{'orders':orders})

def edit_order(request, pk):
    order = get_object_or_404(Order, pk=pk)

    if request.method == "POST":
        form = OrderForm(request.POST, instance=order)
        formset = OrderItemFormSet(request.POST, instance=order)
        # Validate both form and formset
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                order = form.save()       # Save main order
                formset.save()            # Save order items
                order.calculate_total()   # Recalculate total
            return redirect('order_detail', pk=order.pk)
    else:
        form = OrderForm(instance=order)
        formset = OrderItemFormSet(instance=order)
    return render(request, 'store/edit_order.html', {
        'form': form,
        'formset': formset,
        'order': order
    })

def delete_order(request,id):
    order=get_object_or_404(Order,id=id)
    order.delete()
    return redirect('order_list')

def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request,'store/add_product.html',{
        'form':form
    })

def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request,'store/edit_product.html',{
        'form':form
    })

def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request,'store/edit_product.html',{
        'form':form
    })

def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    return redirect('product_list')


def download_invoice(request, pk):
    order = get_object_or_404(Order, pk=pk)
    template = get_template('store/invoice.html')
    html = template.render({'order': order})
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{order.id}.pdf"'
    pisa.CreatePDF(html, dest=response)

    return response
