from django.shortcuts import render, get_object_or_404, redirect
from .models import BloodStock, BloodTransaction
from .forms import BloodStockForm
from requests.models import Patient
from django.contrib import messages
from django.core.mail import send_mail
from requests.views import admin_required
from django.conf import settings

def stock_list(request):
    stocks = BloodStock.objects.all()
    return render(request, 'bloodinventory/stock_list.html', {'stocks': stocks})

def stock_detail(request, pk):
    stock = get_object_or_404(BloodStock, pk=pk)
    return render(request, 'bloodinventory/stock_detail.html', {'stock': stock})

def stock_create(request):
    if request.method == 'POST':
        form = BloodStockForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('bloodinventory:stock_list')
    else:
        form = BloodStockForm()
    return render(request, 'bloodinventory/stock_form.html', {'form': form})

def stock_update(request, pk):
    stock = get_object_or_404(BloodStock, pk=pk)
    if request.method == 'POST':
        form = BloodStockForm(request.POST, instance=stock)
        if form.is_valid():
            form.save()
            return redirect('bloodinventory:stock_list')
    else:
        form = BloodStockForm(instance=stock)
    return render(request, 'bloodinventory/stock_form.html', {'form': form})

def stock_delete(request, pk):
    stock = get_object_or_404(BloodStock, pk=pk)
    if request.method == 'POST':
        stock.delete()
        return redirect('bloodinventory:stock_list')
    return render(request, 'bloodinventory/stock_confirm_delete.html', {'stock': stock})

def check_availability(request):
    blood_type = request.GET.get('blood_type')
    available = False
    units = 0
    if blood_type:
        try:
            stock = BloodStock.objects.get(blood_type=blood_type)
            units = stock.units_available
            available = units > 0
        except BloodStock.DoesNotExist:
            available = False
    return render(request, 'bloodinventory/check_availability.html', {'blood_type': blood_type, 'available': available, 'units': units})

def issue_blood(request):
    if request.method == 'POST':
        blood_type = request.POST.get('blood_type')
        units = int(request.POST.get('units'))
        patient_id = request.POST.get('patient')
        try:
            stock = BloodStock.objects.get(blood_type=blood_type)
            if stock.units_available >= units:
                stock.units_available -= units
                stock.save()
                BloodTransaction.objects.create(
                    blood_type=blood_type,
                    units=units,
                    transaction_type='issue',
                    patient_id=patient_id
                )
                messages.success(request, f"Issued {units} units of {blood_type} blood.")
            else:
                messages.error(request, "Insufficient stock.")
        except BloodStock.DoesNotExist:
            messages.error(request, "Blood type not found.")
        return redirect('bloodinventory:issue_blood')
    patients = Patient.objects.all()
    return render(request, 'bloodinventory/issue_blood.html', {'patients': patients})

def transaction_list(request):
    transactions = BloodTransaction.objects.all().order_by('-date')
    return render(request, 'bloodinventory/transaction_list.html', {'transactions': transactions})

def check_stock_alerts():
    """Check for low stock levels and return alerts"""
    low_stock_threshold = 10  # Minimum units before alert
    alerts = []
    low_stocks = BloodStock.objects.filter(units_available__lte=low_stock_threshold)

    for stock in low_stocks:
        alerts.append({
            'blood_type': stock.blood_type,
            'units_available': stock.units_available,
            'threshold': low_stock_threshold
        })

    return alerts

@admin_required
def stock_alerts(request):
    alerts = check_stock_alerts()
    critical_alerts = [alert for alert in alerts if alert['units_available'] <= 5]
    warning_alerts = [alert for alert in alerts if alert['units_available'] > 5]

    if request.method == 'POST' and 'send_alert' in request.POST:
        # Send stock alert email
        subject = "Blood Bank Stock Alert - Low Inventory"
        message = "Low blood stock alert:\n\n"

        for alert in alerts:
            message += f"{alert['blood_type']}: {alert['units_available']} units remaining (threshold: {alert['threshold']})\n"

        message += "\nPlease arrange for blood donations or procurement.\n\nBlood Bank Management System"

        try:
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, ['maheenaqsa57@gmail.com'])
            messages.success(request, 'Stock alert email sent successfully!')
        except Exception as e:
            messages.error(request, f'Failed to send email: {str(e)}')

    return render(request, 'bloodinventory/stock_alerts.html', {
        'critical_alerts': critical_alerts,
        'warning_alerts': warning_alerts,
        'total_alerts': len(alerts)
    })
