from django.db import models
from django.core.exceptions import ValidationError


class Customer(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.name} ({self.stock} available)"


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def calculate_total(self):
        total = sum(item.get_total() for item in self.items.all())
        self.total_amount = total
        self.save(update_fields=["total_amount"])

    def __str__(self):
        return f"Order #{self.id} - {self.customer.name}"

    class Meta:
        ordering = ['-date']


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2, blank=True)

    def clean(self):
        if self.quantity > self.product.stock:
            raise ValidationError(
                {"quantity": f"Only {self.product.stock} items available in stock."}
            )

    def get_total(self):
        return self.quantity * self.price
    
    def save(self, *args, **kwargs):
        # self.full_clean()
        if self.pk:  # Existing item (editing)
            old_item = OrderItem.objects.get(pk=self.pk)

        # If product changed
            if old_item.product != self.product:
            # Restore old product stock
                old_item.product.stock += old_item.quantity
                old_item.product.save(update_fields=["stock"])

            # Deduct new product stock
                if self.quantity > self.product.stock:
                    raise ValidationError(
                        {"quantity": f"Only {self.product.stock} items available in stock."}
                    )

                self.product.stock -= self.quantity
                self.product.save(update_fields=["stock"])

            else:
            # Same product, quantity changed
                difference = self.quantity - old_item.quantity

                if difference > 0:  # Increased quantity
                    if difference > self.product.stock:
                        raise ValidationError(
                            {"quantity": f"Only {self.product.stock} items available in stock."}
                        )
                    self.product.stock -= difference
                else:  # Decreased quantity
                    self.product.stock += abs(difference)

                self.product.save(update_fields=["stock"])

        else:  # New item
            if self.quantity > self.product.stock:
                raise ValidationError(
                    {"quantity": f"Only {self.product.stock} items available in stock."}
                )

            self.price = self.product.price
            self.product.stock -= self.quantity
            self.product.save(update_fields=["stock"])

        super().save(*args, **kwargs)
        self.order.calculate_total()
    



    def delete(self, *args, **kwargs):
        self.product.stock += self.quantity
        self.product.save(update_fields=["stock"])

        super().delete(*args, **kwargs)
        self.order.calculate_total()

    def __str__(self):
        return f"{self.product.name} × {self.quantity}"