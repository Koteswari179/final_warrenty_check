from django.shortcuts import render

# Create your views here.
# views.py
import re
from django.shortcuts import render
from django.core.files.base import ContentFile
from .forms import PurchaseForm
from .models import Purchase

def add_purchase(request):
    already_exist = []
    saved_serials = []
    total_saved = 0

    if request.method == "POST":
        form = PurchaseForm(request.POST, request.FILES)
        if form.is_valid():
            invoice_number = form.cleaned_data['invoice_number']
            purchase_company = form.cleaned_data['purchase_company']
            purchase_date = form.cleaned_data['purchase_date']
            invoice_file = form.cleaned_data.get('invoice_file')

            product_names = request.POST.getlist("product_name[]")
            serial_numbers = request.POST.getlist("serial_number[]")
            descriptions = request.POST.getlist("description[]")
            warranty_years_list = request.POST.getlist("warranty_years[]")

            for i in range(len(product_names)):
                raw_serials = serial_numbers[i]
                serial_list = [s.strip() for s in re.split(r'[,\n\s]+', raw_serials) if s.strip()]

                for sn in serial_list:
                    if Purchase.objects.filter(serial_number=sn).exists():
                        already_exist.append(sn)
                        continue

                    file_copy = None
                    if invoice_file:
                        invoice_file.seek(0)
                        file_copy = ContentFile(invoice_file.read(), name=invoice_file.name)

                    purchase = Purchase(
                        product_name=product_names[i],
                        invoice_number=invoice_number,
                        purchase_company=purchase_company,
                        serial_number=sn,
                        purchase_date=purchase_date,
                        description=descriptions[i],
                        invoice_file=file_copy,
                        warranty_years=int(warranty_years_list[i] or 0)
                    )
                    purchase.save()
                    saved_serials.append(sn)
                    total_saved += 1

            return render(request, "purchase_form.html", {
                "form": PurchaseForm(),
                "saved_serials": saved_serials,
                "already_exist": already_exist,
                "total_saved": total_saved
            })

    else:
        form = PurchaseForm()

    return render(request, "purchase_form.html", {
        "form": form,
        "saved_serials": [],
        "already_exist": [],
        "total_saved": 0
    })


from django.shortcuts import render
from .models import Purchase
from .models import Purchase, UpdatePurchase


def purchase_list(request):
    purchases = Purchase.objects.all().order_by('-purchase_date')

    return render(request, 'purchase_list.html', {'purchases': purchases})


import re
from django.shortcuts import render
from datetime import timedelta
from dateutil.relativedelta import relativedelta
from .models import Sell
from .forms import SellForm
from app.models import Purchase  # replace 'app' with your purchase app name

import re
from django.shortcuts import render
from .models import Sell
from .forms import SellForm
from app.models import Purchase  # replace app with your purchase app name


def add_sell(request):
    already_exist = []
    saved_serials = []

    if request.method == "POST":
        form = SellForm(request.POST, request.FILES)

        if form.is_valid():
            # ---------- MAIN INVOICE ----------
            sell_invoice_number = form.cleaned_data['sell_invoice_number']
            customer_name = form.cleaned_data['customer_name']
            sell_date = form.cleaned_data['sell_date']
            sell_invoice_file = form.cleaned_data.get('sell_invoice_file')

            # ---------- PRODUCT DATA ----------
            product_names = request.POST.getlist("product_name[]")
            serial_numbers = request.POST.getlist("serial_number[]")
            descriptions = request.POST.getlist("description[]")
            warranty_list = request.POST.getlist("warranty_years[]")

            product_count = 0

            for i in range(len(product_names)):
                product_name = product_names[i].strip()
                description = descriptions[i].strip()

                # Warranty years safe conversion
                try:
                    warranty_years = int(warranty_list[i])
                except:
                    warranty_years = 0

                # Split multiple serial numbers
                raw_serials = serial_numbers[i]
                serial_list = re.split(r'[,|\n|\s]+', raw_serials)
                serial_list = [s.strip() for s in serial_list if s.strip()]

                for serial_no in serial_list:
                    # Skip if serial already sold
                    if Sell.objects.filter(serial_number=serial_no).exists():
                        already_exist.append(serial_no)
                        continue

                    # Get Purchase object if exists
                    try:
                        product_obj = Purchase.objects.get(serial_number=serial_no)
                    except Purchase.DoesNotExist:
                        product_obj = None

                    # Create Sell record
                    Sell.objects.create(
                        sell_invoice_number=sell_invoice_number,
                        customer_name=customer_name,
                        sell_date=sell_date,
                        sell_invoice_file=sell_invoice_file,
                        product=product_obj,
                        product_name=product_name,
                        serial_number=serial_no,
                        description=description,
                        warranty_years=warranty_years,  # model calculates end date
                    )

                    saved_serials.append(serial_no)
                    product_count += 1

            return render(request, "sell_form.html", {
                "form": SellForm(),
                "saved_serials": saved_serials,
                "already_exist": already_exist,
                "product_count": product_count,
            })

    else:
        form = SellForm()

    return render(request, "sell_form.html", {"form": form})

# def add_sell(request):
#     already_exist = []
#     saved_serials = []

#     if request.method == "POST":
#         form = SellForm(request.POST, request.FILES)

#         if form.is_valid():
#             # ---------- MAIN INVOICE ----------
#             sell_invoice_number = form.cleaned_data['sell_invoice_number']
#             customer_name = form.cleaned_data['customer_name']
#             sell_date = form.cleaned_data['sell_date']
#             sell_invoice_file = form.cleaned_data.get('sell_invoice_file')

#             # ---------- PRODUCT DATA ----------
#             product_names = request.POST.getlist("product_name[]")
#             serial_numbers = request.POST.getlist("serial_number[]")
#             descriptions = request.POST.getlist("description[]")
#             warranty_list = request.POST.getlist("warranty_years[]")

#             product_count = 0  # To track successfully saved products

#             for i in range(len(product_names)):
#                 product_name = product_names[i].strip()
#                 description = descriptions[i].strip()

#                 # Get warranty years safely
#                 try:
#                     warranty_years = int(warranty_list[i])
#                 except:
#                     warranty_years = 0

#                 # Split multiple serials by comma, space, or newline
#                 raw_serials = serial_numbers[i]
#                 serial_list = re.split(r'[,|\n|\s]+', raw_serials)
#                 serial_list = [s.strip() for s in serial_list if s.strip()]

#                 for serial_no in serial_list:
#                     # Skip if serial already exists
#                     if Sell.objects.filter(serial_number=serial_no).exists():
#                         already_exist.append(serial_no)
#                         continue

#                     # Try to get corresponding Purchase object
#                     try:
#                         product_obj = Purchase.objects.get(serial_number=serial_no)
#                     except Purchase.DoesNotExist:
#                         product_obj = None  # Optional: handle missing purchase

#                     # Calculate warranty end date (-1 day logic)
#                     if sell_date and warranty_years > 0:
#                         warranty_end_date = sell_date + relativedelta(years=warranty_years) - timedelta(days=1)
#                     else:
#                         warranty_end_date = None

#                     # Save Sell object
#                     Sell.objects.create(
#                         sell_invoice_number=sell_invoice_number,
#                         customer_name=customer_name,
#                         sell_date=sell_date,
#                         sell_invoice_file=sell_invoice_file,
#                         product=product_obj,
#                         product_name=product_name,
#                         serial_number=serial_no,
#                         description=description,
#                         warranty_years=warranty_years,
#                         warranty_end_date=warranty_end_date,
#                     )

#                     saved_serials.append(serial_no)
#                     product_count += 1

#             return render(request, "sell_form.html", {
#                 "form": SellForm(),
#                 "saved_serials": saved_serials,
#                 "already_exist": already_exist,
#                 "product_count": product_count,
#             })

#     else:
#         form = SellForm()

#     return render(request, "sell_form.html", {"form": form})



from .models import Sell
from django.shortcuts import render, get_object_or_404, redirect
from .forms import SellForm

def sell_list(request):
    sells = Sell.objects.all().order_by('-sell_date')
    return render(request, "sell_list.html", {"sells": sells})


def sell_detail(request, id):
    sell = get_object_or_404(Sell, id=id)
    return render(request, "sell_detail.html", {"sell": sell})



from django.db.models import Q
from django.shortcuts import render
from .models import Purchase, Sell

def global_search(request):
    query = request.GET.get("q", "")

    purchases = []
    sells = []

    if query:
        purchases = Purchase.objects.filter(
            Q(product_name__icontains=query) |
            Q(serial_number__icontains=query) |
            Q(purchase_company__icontains=query) |
            Q(description__icontains=query) |
            Q(purchase_date__icontains=query)
        )

        sells = Sell.objects.filter(
            Q(product_name__icontains=query) |
            Q(serial_number__icontains=query) |
            Q(customer_name__icontains=query) |
            Q(description__icontains=query) |
            Q(sell_date__icontains=query)
        )

    return render(request, "search_result.html", {
        "query": query,
        "purchases": purchases,
        "sells": sells
    })


def home(request):
    return render(request, 'home.html')



# views.py
# from django.shortcuts import render, redirect
# from .forms import UpdatePurchaseForm
# from .models import UpdatePurchase

# import re
# from django.shortcuts import render
# from .forms import UpdatePurchaseForm
# from .models import UpdatePurchase

# def update_purchase_create(request):
#     updated = False
#     if request.method == 'POST':
#         form = UpdatePurchaseForm(request.POST, request.FILES)
#         if form.is_valid():
#             # Get the serial numbers from the form
#             raw_serials = form.cleaned_data['serial_number']
#             serial_list = re.split(r'[,|\n|\s]+', raw_serials)  # split by comma, newline, or space
#             serial_list = [s.strip() for s in serial_list if s.strip()]

#             # Save each serial number as a separate row
#             for serial in serial_list:
#                 UpdatePurchase.objects.create(
#                     serial_number=serial,
#                     Purchase_update_invoice_number=form.cleaned_data['Purchase_update_invoice_number'],
#                     warranty_years=form.cleaned_data['warranty_years'],
#                     invoice_file=form.cleaned_data['invoice_file']
#                 )
#             updated = True
#             form = UpdatePurchaseForm()  # reset form after save
#     else:
#         form = UpdatePurchaseForm()
#     return render(request, 'update_purchase.html', {'form': form, 'updated': updated})


import re
from datetime import timedelta
from dateutil.relativedelta import relativedelta
from django.shortcuts import render
from .forms import UpdatePurchaseForm
from .models import UpdatePurchase, Purchase

def update_purchase_create(request):
    updated = False

    if request.method == 'POST':
        form = UpdatePurchaseForm(request.POST, request.FILES)

        if form.is_valid():
            raw_serials = form.cleaned_data['serial_number']
            serial_list = re.split(r'[,|\n|\s]+', raw_serials)
            serial_list = [s.strip() for s in serial_list if s.strip()]

            added_warranty_years = form.cleaned_data['warranty_years']

            for serial in serial_list:

                # 1️⃣ Save UpdatePurchase (separate row)
                UpdatePurchase.objects.create(
                    serial_number=serial,
                    Purchase_update_invoice_number=form.cleaned_data['Purchase_update_invoice_number'],
                    warranty_years=added_warranty_years,
                    invoice_file=form.cleaned_data['invoice_file']
                )

                # 2️⃣ Update Purchase table
                try:
                    purchase = Purchase.objects.get(serial_number=serial)

                    total_warranty_years = purchase.warranty_years + added_warranty_years

                    warranty_end_date = (
                        purchase.purchase_date
                        + relativedelta(years=total_warranty_years)
                        - timedelta(days=1)
                    )

                    purchase.warranty_years = total_warranty_years
                    purchase.warranty_end_date = warranty_end_date
                    purchase.save()

                except Purchase.DoesNotExist:
                    continue

            updated = True
            form = UpdatePurchaseForm()

    else:
        form = UpdatePurchaseForm()

    return render(request, 'update_purchase.html', {
        'form': form,
        'updated': updated
    })



from django.shortcuts import render
from .models import UpdatePurchase

def update_purchase_list(request):
    # Get all updates, most recent first
    updates_list = UpdatePurchase.objects.all().order_by('-updated_at')

    return render(request, 'update_purchase_list.html', {
        'updates_list': updates_list
    })
