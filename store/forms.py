from django import forms
from django.forms import inlineformset_factory
from .models import Order, OrderItem,Customer,Product


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer']
        widgets={
            'customer':forms.Select(attrs={
                'class':'form-control'
            })
        }


class OrderItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ['product', 'quantity']


OrderItemFormSet = inlineformset_factory(
    Order,
    OrderItem,
    form=OrderItemForm,
    extra=1,
    can_delete=True
)

class CustomerForm(forms.ModelForm):

    class Meta:
        model = Customer
        fields = ['name', 'email', 'phone']

        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control'}),
            'email': forms.EmailInput(attrs={'class':'form-control'}),
            'phone': forms.TextInput(attrs={'class':'form-control'}),
        }

class ProductForm(forms.ModelForm):
    class Meta:
        model=Product
        fields=['name','price','stock']