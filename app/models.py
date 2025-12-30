from django.db import models

# Create your models here.
#from django.db import models

# class Purchase(models.Model):
#     product_name = models.CharField(max_length=255)
#     invoice_number = models.CharField(max_length=100)
#     purchase_company = models.CharField(max_length=255)
#     serial_number = models.CharField(max_length=100, unique=True, null=True, blank=True)
#     purchase_date = models.DateField(null=True, blank=True)
#     description = models.TextField()
#     invoice_file = models.FileField(upload_to='invoices/')
#     warranty_years = models.PositiveIntegerField(null=True, blank=True)
#     warranty_end_date = models.DateField(null=True, blank=True)

#     def __str__(self):
#         return f"{self.product_name} - {self.invoice_number}"
# models.py
from django.db import models
from datetime import timedelta

class Purchase(models.Model):
    product_name = models.CharField(max_length=255)
    invoice_number = models.CharField(max_length=100)
    purchase_company = models.CharField(max_length=255)
    serial_number = models.CharField(max_length=100, unique=True, null=True, blank=True)
    purchase_date = models.DateField(null=True, blank=True)
    description = models.TextField()
    invoice_file = models.FileField(upload_to='invoices/')
    warranty_years = models.PositiveIntegerField(null=True, blank=True)
    warranty_end_date = models.DateField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.purchase_date and self.warranty_years:
            try:
                # purchase_date + years - 1 day
                self.warranty_end_date = self.purchase_date.replace(
                    year=self.purchase_date.year + self.warranty_years
                ) - timedelta(days=1)
            except ValueError:
                # leap year fallback
                self.warranty_end_date = self.purchase_date + timedelta(
                    days=365 * self.warranty_years
                ) - timedelta(days=1)

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product_name} - {self.invoice_number}"


# from datetime import timedelta
from dateutil.relativedelta import relativedelta

class Sell(models.Model):
    sell_invoice_number = models.CharField(max_length=100)
    customer_name = models.CharField(max_length=255)
    sell_date = models.DateField(null=True, blank=True)
    sell_invoice_file = models.FileField(upload_to="sell_invoices/", null=True, blank=True)

    product = models.ForeignKey(Purchase, on_delete=models.SET_NULL, null=True, blank=True)
    serial_number = models.CharField(max_length=255, null=True, blank=True)
    product_name = models.CharField(max_length=255)

    description = models.TextField()
    warranty_years = models.PositiveIntegerField(null=True, blank=True)
    warranty_end_date = models.DateField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.sell_date and self.warranty_years:
            self.warranty_end_date = (
                self.sell_date
                + relativedelta(years=self.warranty_years)
                - timedelta(days=1)   # ✅ before day logic
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.sell_invoice_number} - {self.customer_name}"



from django.db import models

class UpdatePurchase(models.Model):
    serial_number = models.CharField(
        max_length=100,
        unique=True
    )
    Purchase_update_invoice_number = models.CharField(max_length=100)
    warranty_years = models.PositiveIntegerField()
    invoice_file = models.FileField(
        upload_to='invoices/',
        blank=True,
        null=True
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.serial_number} - {self.Purchase_update_invoice_number}"
