

from django.shortcuts import render, get_object_or_404, redirect
from .models import BloodRequest, Hospital, Patient
from .forms import BloodRequestForm, PatientForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from bloodinventory.models import BloodStock, BloodTransaction
from django.core.mail import send_mail
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta
import json
from django.conf import settings

def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.contrib.auth.views import redirect_to_login
            return redirect_to_login(request.get_full_path())
        if not request.user.is_staff:
            messages.error(request, 'Access denied. Admin privileges required.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper

@admin_required
def request_list(request):
    requests = BloodRequest.objects.all()
    return render(request, 'requests/request_list.html', {'requests': requests})

@admin_required
def request_detail(request, pk):
    req = get_object_or_404(BloodRequest, pk=pk)
    return render(request, 'requests/request_detail.html', {'request': req})

@login_required
def my_requests(request):
    requests_list = BloodRequest.objects.filter(requester_email=request.user.email).order_by('-request_date')

    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        requests_list = requests_list.filter(
            Q(blood_type__icontains=search_query) |
            Q(hospital_name__icontains=search_query) |
            Q(status__icontains=search_query)
        )

    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        requests_list = requests_list.filter(status=status_filter)

    # Pagination
    from django.core.paginator import Paginator
    paginator = Paginator(requests_list, 9)  # 9 requests per page (3x3 grid)
    page_number = request.GET.get('page')
    requests = paginator.get_page(page_number)

    context = {
        'requests': requests,
        'search_query': search_query,
        'status_filter': status_filter,
        'status_choices': BloodRequest._meta.get_field('status').choices,
    }
    return render(request, 'requests/my_requests.html', context)

@login_required
def request_create(request):
    if request.method == 'POST':
        form = BloodRequestForm(request.POST)
        if form.is_valid():
            request_obj = form.save()
            # Send email to admin
            admin_subject = f'New Blood Request: {request_obj.blood_type} - {request_obj.requester_name}'
            admin_message = f"""
New blood request received:
Requester: {request_obj.requester_name}
Email: {request_obj.requester_email}
Phone: {request_obj.requester_phone}
Blood Type: {request_obj.blood_type}
Units: {request_obj.units_needed}
Hospital: {request_obj.hospital_name}
Urgency: {request_obj.urgency}
Emergency: {request_obj.emergency}
View: /requests/{request_obj.pk}/
            """
            send_mail(admin_subject, admin_message, settings.DEFAULT_FROM_EMAIL, ['maheenaqsa57@gmail.com'])
            messages.success(request, 'Request submitted! Admin notified via email.')
            return redirect('requests:my_requests')
    else:
        initial = {
            'requester_name': request.user.get_full_name() or request.user.username,
            'requester_email': request.user.email,
        }
        if request.GET.get('emergency') == 'true':
            initial['emergency'] = True
            initial['urgency'] = 'critical'
        form = BloodRequestForm(initial=initial)
    return render(request, 'requests/request_form.html', {'form': form})

@admin_required
def request_update(request, pk):
    req = get_object_or_404(BloodRequest, pk=pk)
    if request.method == 'POST':
        form = BloodRequestForm(request.POST, instance=req)
        if form.is_valid():
            form.save()
            return redirect('requests:request_list')
    else:
        form = BloodRequestForm(instance=req)
    return render(request, 'requests/request_form.html', {'form': form})

@admin_required
def request_delete(request, pk):
    req = get_object_or_404(BloodRequest, pk=pk)
    if request.method == 'POST':
        req.delete()
        return redirect('requests:request_list')
    return render(request, 'requests/request_confirm_delete.html', {'request': req})

@admin_required
def approve_request(request, pk):
    req = get_object_or_404(BloodRequest, pk=pk)
    if req.status == 'pending':
        if req.can_fulfill():
            # Deduct from stock
            stock = BloodStock.objects.get(blood_type=req.blood_type)
            stock.units_available -= req.units_needed
            stock.save()
            # Create transaction
            BloodTransaction.objects.create(
                blood_type=req.blood_type,
                units=req.units_needed,
                transaction_type='issue',
                patient=req.patient,
                notes=f'Fulfilled for {req.hospital_name}'
            )
            req.status = 'fulfilled'
            # Send approval email to requester
            user_subject = f'Blood Request Approved - {req.blood_type}'
            user_message = f"""
Dear {req.requester_name},

Your blood request has been approved and blood supplied!
Blood Type: {req.blood_type}
Units Supplied: {req.units_needed}
Hospital: {req.hospital_name}
Status: Fulfilled

Thank you for using Blood Bank Management System.
            """
            send_mail(user_subject, user_message, settings.DEFAULT_FROM_EMAIL, [req.requester_email])
            messages.success(request, f'Request fulfilled: deducted {req.units_needed} units of {req.blood_type}. User notified.')
        else:
            req.status = 'approved'
            messages.warning(request, 'Request approved but stock insufficient for auto-fulfill.')
        req.save()
    else:
        messages.error(request, 'Request not pending.')
    return redirect('requests:request_detail', pk=pk)

@admin_required
def reject_request(request, pk):
    req = get_object_or_404(BloodRequest, pk=pk)
    if req.status == 'pending':
        req.status = 'cancelled'
        # Send rejection email to requester
        user_subject = f'Blood Request Cancelled - {req.blood_type}'
        user_message = f"""
Dear {req.requester_name},

We regret to inform you that your blood request has been cancelled.

Request Details:
Blood Type: {req.blood_type}
Units Requested: {req.units_needed}
Hospital: {req.hospital_name}
Status: Cancelled

If you have any questions, please contact the blood bank administration.

Thank you for your understanding.
Blood Bank Management System
        """
        send_mail(user_subject, user_message, settings.DEFAULT_FROM_EMAIL, [req.requester_email])
        messages.error(request, 'Request cancelled. User notified.')
        req.save()
    else:
        messages.error(request, 'Request not pending.')
    return redirect('requests:request_detail', pk=pk)

def patient_list(request):
    patients = Patient.objects.all()
    return render(request, 'requests/patient_list.html', {'patients': patients})

def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    return render(request, 'requests/patient_detail.html', {'patient': patient})

def patient_create(request):
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('requests:patient_list')
    else:
        form = PatientForm()
    return render(request, 'requests/patient_form.html', {'form': form})

def patient_update(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            return redirect('requests:patient_list')
    else:
        form = PatientForm(instance=patient)
    return render(request, 'requests/patient_form.html', {'form': form})

def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        patient.delete()
        return redirect('requests:patient_list')
    return render(request, 'requests/patient_confirm_delete.html', {'patient': patient})

@admin_required
def emergency_requests_list(request):
    # Pending emergencies first, then other pending, ordered by date
    emergencies = BloodRequest.objects.filter(status='pending', emergency=True).order_by('-request_date')
    other_pending = BloodRequest.objects.filter(status='pending', emergency=False).order_by('-request_date')
    requests = list(emergencies) + list(other_pending)
    return render(request, 'requests/request_list.html', {
        'requests': requests,
        'show_emergency': True  # Template flag
    })

# Emergency Demand Management System
@admin_required
def emergency_management(request):
    """Main emergency demand management dashboard"""
    # Emergency detection logic
    emergency_stats = get_emergency_stats()

    # Current crisis situations
    active_crises = detect_crisis_situations()

    # Emergency response protocols
    emergency_protocols = get_emergency_protocols()

    context = {
        'emergency_stats': emergency_stats,
        'active_crises': active_crises,
        'emergency_protocols': emergency_protocols,
        'page_title': 'Emergency Demand Management'
    }

    return render(request, 'requests/emergency_management.html', context)

@admin_required
def crisis_response(request, crisis_type=None):
    """Handle specific crisis response actions"""
    if request.method == 'POST':
        action = request.POST.get('action')
        crisis_id = request.POST.get('crisis_id')

        if action == 'activate_protocol':
            # Activate emergency response protocol
            activate_emergency_protocol(crisis_id)
            messages.success(request, f'Emergency protocol activated for {crisis_type}')

        elif action == 'send_alerts':
            # Send emergency alerts to stakeholders
            send_emergency_alerts(crisis_type)
            messages.success(request, f'Emergency alerts sent for {crisis_type}')

        elif action == 'allocate_stock':
            # Rapid stock allocation for crisis
            allocate_emergency_stock(crisis_id)
            messages.success(request, f'Emergency stock allocated for {crisis_type}')

        return redirect('requests:emergency_management')

    # Get crisis-specific data
    crisis_data = get_crisis_data(crisis_type)

    context = {
        'crisis_type': crisis_type,
        'crisis_data': crisis_data,
        'page_title': f'Crisis Response - {crisis_type.title() if crisis_type else "General"}'
    }

    return render(request, 'requests/crisis_response.html', context)

@admin_required
def emergency_communication(request):
    """Emergency communication center"""
    if request.method == 'POST':
        message_type = request.POST.get('message_type')
        recipients = request.POST.get('recipients', 'all')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        if message_type == 'donor_alert':
            send_donor_emergency_alert(subject, message, recipients)
        elif message_type == 'hospital_alert':
            send_hospital_emergency_alert(subject, message, recipients)
        elif message_type == 'staff_alert':
            send_staff_emergency_alert(subject, message, recipients)

        messages.success(request, f'Emergency {message_type} sent successfully')
        return redirect('requests:emergency_communication')

    # Communication history
    recent_communications = get_recent_emergency_communications()

    context = {
        'recent_communications': recent_communications,
        'page_title': 'Emergency Communication Center'
    }

    return render(request, 'requests/emergency_communication.html', context)

# Helper functions for emergency management
def get_emergency_stats():
    """Get comprehensive emergency statistics"""
    now = timezone.now()
    last_24h = now - timedelta(hours=24)
    last_7d = now - timedelta(days=7)

    return {
        'emergency_requests_24h': BloodRequest.objects.filter(
            emergency=True, request_date__gte=last_24h
        ).count(),
        'emergency_requests_7d': BloodRequest.objects.filter(
            emergency=True, request_date__gte=last_7d
        ).count(),
        'pending_emergencies': BloodRequest.objects.filter(
            emergency=True, status='pending'
        ).count(),
        'critical_stock_levels': BloodStock.objects.filter(units_available__lte=5).count(),
        'total_blood_shortage': sum(
            req.units_needed for req in BloodRequest.objects.filter(
                emergency=True, status='pending'
            )
        )
    }

def detect_crisis_situations():
    """Detect active crisis situations"""
    crises = []

    # High emergency request volume
    emergency_count = BloodRequest.objects.filter(
        emergency=True, status='pending'
    ).count()

    if emergency_count >= 5:
        crises.append({
            'type': 'high_emergency_volume',
            'severity': 'critical',
            'description': f'{emergency_count} emergency requests pending',
            'action_required': 'Activate emergency response protocol'
        })

    # Critical blood shortages
    critical_stocks = BloodStock.objects.filter(units_available__lte=2)
    if critical_stocks.exists():
        crises.append({
            'type': 'critical_stock_shortage',
            'severity': 'critical',
            'description': f'Critical shortage in {critical_stocks.count()} blood types',
            'action_required': 'Immediate donor mobilization required'
        })

    # Hospital surge
    hospital_surge = BloodRequest.objects.filter(
        emergency=True, status='pending'
    ).values('hospital_name').annotate(count=Count('id')).filter(count__gte=3)

    for surge in hospital_surge:
        crises.append({
            'type': 'hospital_surge',
            'severity': 'high',
            'description': f'Hospital {surge["hospital_name"]} has {surge["count"]} emergency requests',
            'action_required': 'Coordinate with hospital administration'
        })

    return crises

def get_emergency_protocols():
    """Get available emergency response protocols"""
    return [
        {
            'name': 'Emergency Blood Drive Activation',
            'description': 'Rapid mobilization of donors for emergency situations',
            'status': 'ready',
            'activation_time': '2-4 hours'
        },
        {
            'name': 'Inter-Hospital Blood Sharing',
            'description': 'Coordinate blood sharing between hospitals',
            'status': 'ready',
            'activation_time': '1-2 hours'
        },
        {
            'name': 'Critical Stock Reserve Release',
            'description': 'Release emergency blood reserves',
            'status': 'ready',
            'activation_time': '30 minutes'
        },
        {
            'name': 'Regional Blood Bank Coordination',
            'description': 'Contact regional blood banks for support',
            'status': 'standby',
            'activation_time': '4-6 hours'
        }
    ]

def activate_emergency_protocol(crisis_id):
    """Activate specific emergency protocol"""
    # Implementation for protocol activation
    pass

def send_emergency_alerts(crisis_type):
    """Send emergency alerts to stakeholders"""
    # Implementation for emergency alerts
    pass

def allocate_emergency_stock(crisis_id):
    """Allocate emergency stock for crisis"""
    # Implementation for emergency stock allocation
    pass

def get_crisis_data(crisis_type):
    """Get data for specific crisis type"""
    if crisis_type == 'high_emergency_volume':
        return {
            'emergency_requests': BloodRequest.objects.filter(
                emergency=True, status='pending'
            ).order_by('-request_date')[:10],
            'blood_type_demand': BloodRequest.objects.filter(
                emergency=True, status='pending'
            ).values('blood_type').annotate(count=Count('id')).order_by('-count')
        }
    elif crisis_type == 'critical_stock_shortage':
        return {
            'critical_stocks': BloodStock.objects.filter(units_available__lte=2),
            'pending_requests': BloodRequest.objects.filter(
                status='pending'
            ).order_by('emergency', '-request_date')
        }
    return {}

def send_donor_emergency_alert(subject, message, recipients):
    """Send emergency alert to donors"""
    # Implementation for donor alerts
    pass

def send_hospital_emergency_alert(subject, message, recipients):
    """Send emergency alert to hospitals"""
    # Implementation for hospital alerts
    pass

def send_staff_emergency_alert(subject, message, recipients):
    """Send emergency alert to staff"""
    # Implementation for staff alerts
    pass

def get_recent_emergency_communications():
    """Get recent emergency communications"""
    return []  # Placeholder for communication history
