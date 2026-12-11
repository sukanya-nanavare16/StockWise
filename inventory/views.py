from django.shortcuts import render,redirect
from django.db.models import Q
from datetime import date, timedelta
from .models import Product, StockTransaction

from django.http import HttpResponse
import csv
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required

@login_required
def product_list(request):
    all_products = Product.objects.all()

    today = date.today()
    next_week = today + timedelta(days=7)

    for product in all_products:
        if product.quantity <= 5:
            product.stock_status = "Low Stock"
        else:
            product.stock_status = "In Stock"

        if product.expiry_date < today:
            product.expiry_status = "Expired"
        elif product.expiry_date <= next_week:
            product.expiry_status = "Expiring Soon"
        else:
            product.expiry_status = "Fresh"

    total_products = all_products.count()
    low_stock_count = all_products.filter(quantity__lte=5).count()
    expiring_count = all_products.filter(
        expiry_date__gte=today,
        expiry_date__lte=next_week
    ).count()
    expired_count = all_products.filter(
        expiry_date__lt=today
    ).count()

    # Category-wise product count
    category_counts = {}

    for product in all_products:
        category = product.category

        if category not in category_counts:
            category_counts[category] = 0

        category_counts[category] += 1

    category_labels = list(category_counts.keys())
    category_values = list(category_counts.values())

    # Product-wise stock quantity
    product_labels = list(
        all_products.values_list('name', flat=True)
    )

    product_quantities = list(
        all_products.values_list('quantity', flat=True)
    )

    # Expiry status chart
    fresh_count = total_products - expired_count - expiring_count

    expiry_labels = ['Expired', 'Expiring Soon', 'Fresh']
    expiry_values = [
        expired_count,
        expiring_count,
        fresh_count
    ]

    search_query = request.GET.get('search', '')
    selected_category = request.GET.get('category', '')

    products = all_products

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(category__icontains=search_query)
        )

    if selected_category:
        products = products.filter(category=selected_category)

    categories = Product.objects.values_list(
        'category', flat=True
    ).distinct()


    return render(request, 'inventory/product_list.html', {
        'products': products,
        'total_products': total_products,
        'low_stock_count': low_stock_count,
        'expiring_count': expiring_count,
        'expired_count': expired_count,
        'search_query': search_query,
        'selected_category': selected_category,
        'categories': categories,

        'category_labels': category_labels,
        'category_values': category_values,
        'product_labels': product_labels,
        'product_quantities': product_quantities,
        'expiry_labels': expiry_labels,
        'expiry_values': expiry_values,
    })

    

@login_required

def add_product(request):
    if request.method == "POST":
        name = request.POST.get('name')
        category = request.POST.get('category')
        quantity = request.POST.get('quantity')
        price = request.POST.get('price')
        expiry_date = request.POST.get('expiry_date')

        Product.objects.create(
            name=name,
            category=category,
            quantity=quantity,
            price=price,
            expiry_date=expiry_date
        )

        return redirect('product_list')

    return render(request, 'inventory/add_product.html')


@login_required
def edit_product(request, product_id):
    product = Product.objects.get(id=product_id)

    if request.method == "POST":
        product.name = request.POST.get('name')
        product.category = request.POST.get('category')
        product.quantity = request.POST.get('quantity')
        product.price = request.POST.get('price')
        product.expiry_date = request.POST.get('expiry_date')

        product.save()

        return redirect('product_list')

    return render(request, 'inventory/edit_product.html', {
        'product': product
    })

@login_required
def delete_product(request, product_id):
    product = Product.objects.get(id=product_id)

    if request.method == "POST":
        product.delete()
        return redirect('product_list')

    return render(request, 'inventory/delete_product.html', {
        'product': product
    })

@login_required
def stock_update(request, product_id):
    product = Product.objects.get(id=product_id)

    if request.method == "POST":
        transaction_type = request.POST.get('transaction_type')
        quantity = int(request.POST.get('quantity', 0))

        if quantity > 0:

            if transaction_type == 'IN':
                product.quantity += quantity
                product.save()

            elif transaction_type == 'OUT':
                if quantity <= product.quantity:
                    product.quantity -= quantity
                    product.save()
                else:
                    return render(request, 'inventory/stock_update.html', {
                        'product': product,
                        'error': 'Not enough stock available!'
                    })

            StockTransaction.objects.create(
                product=product,
                transaction_type=transaction_type,
                quantity=quantity
            )

            return redirect('product_list')

    return render(request, 'inventory/stock_update.html', {
        'product': product
    })


@login_required
def transaction_history(request):
    transactions = StockTransaction.objects.all().order_by('-date')

    return render(request, 'inventory/transaction_history.html', {
        'transactions': transactions,
    })



from datetime import date, timedelta

@login_required
def expiry_alerts(request):
    today = date.today()
    next_seven_days = today + timedelta(days=7)

    expired_products = Product.objects.filter(
        expiry_date__lt=today
    )

    expiring_products = Product.objects.filter(
        expiry_date__gte=today,
        expiry_date__lte=next_seven_days
    )

    return render(request, 'inventory/expiry_alerts.html', {
        'expired_products': expired_products,
        'expiring_products': expiring_products,
    })


@login_required
def inventory_reports(request):
    products = Product.objects.all()

    total_quantity = 0
    total_value = 0
    category_data = {}

    for product in products:
        product_value = product.quantity * product.price
        product.total_value = product_value
        total_quantity += product.quantity
        total_value += product_value

        if product.category not in category_data:
            category_data[product.category] = {
                'quantity': 0,
                'value': 0,
            }

        category_data[product.category]['quantity'] += product.quantity
        category_data[product.category]['value'] += product_value

    return render(request, 'inventory/inventory_reports.html', {
        'products': products,
        'total_quantity': total_quantity,
        'total_value': total_value,
        'category_data': category_data,
    })


@login_required
def download_inventory_pdf(request):
    products = Product.objects.all()

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="StockWise_Inventory_Report.pdf"'

    pdf = SimpleDocTemplate(response, pagesize=A4)
    styles = getSampleStyleSheet()

    elements = []

    title = Paragraph("StockWise Inventory Report", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 20))

    table_data = [
        ['Product', 'Category', 'Quantity', 'Price', 'Expiry Date', 'Value']
    ]

    total_quantity = 0
    total_value = 0

    for product in products:
        product_value = product.quantity * product.price

        total_quantity += product.quantity
        total_value += product_value

        table_data.append([
            product.name,
            product.category,
            str(product.quantity),
            f"Rs. {product.price}",
            product.expiry_date.strftime('%d-%m-%Y'),
            f"Rs. {product_value:.2f}",
        ])

    table_data.append([
        'TOTAL',
        '',
        str(total_quantity),
        '',
        '',
        f"Rs. {total_value:.2f}",
    ])

    table = Table(table_data, repeatRows=1)

    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
    ]))

    elements.append(table)

    pdf.build(elements)

    return response





def user_login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            auth_login(request, user)
            return redirect('product_list')

        return render(request, 'inventory/login.html', {
            'error': 'Invalid username or password!'
        })

    return render(request, 'inventory/login.html')


def user_register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('user_login')
    else:
        form = UserCreationForm()

    return render(request, 'inventory/register.html', {
        'form': form
    })


def user_logout(request):
    auth_logout(request)
    return redirect('user_login')





@login_required
def download_inventory_csv(request):
    products = Product.objects.all()

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="StockWise_Inventory_Report.csv"'

    writer = csv.writer(response)

    writer.writerow([
        'Product Name',
        'Category',
        'Quantity',
        'Price',
        'Expiry Date',
        'Total Value'
    ])

    total_quantity = 0
    total_value = 0

    for product in products:
        product_value = product.quantity * product.price

        total_quantity += product.quantity
        total_value += product_value

        writer.writerow([
            product.name,
            product.category,
            product.quantity,
            product.price,
            product.expiry_date,
            product_value
        ])

    writer.writerow([])
    writer.writerow([
        'TOTAL',
        '',
        total_quantity,
        '',
        '',
        total_value
    ])

    return response
