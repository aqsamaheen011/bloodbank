from django.shortcuts import render, redirect
from django.views.generic import CreateView
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from bloodcamp.models import BloodCamp
from requests.views import admin_required
from django.conf import settings

# def custom_login(request):
#     if request.user.is_authenticated:
#         return redirect('home')

#     if request.method == 'POST':
#         form = AuthenticationForm(request, data=request.POST)
#         role = request.POST.get('role')
#         print(f"Login attempt with role: {role}")

#         if form.is_valid():
#             username = form.cleaned_data.get('username')
#             password = form.cleaned_data.get('password')
#             user = authenticate(username=username, password=password)

#             if user is not None:
#                 login(request, user)

#                 # Set session variable for role
#                 if role == 'admin':
#                     request.session['user_role'] = 'admin'
#                     messages.success(request, f'Welcome back, Admin {user.username}! Full admin access granted.')
#                     print(f"Admin {user.username} logged in with full access.")
#                     return redirect('admin_dashboard')
#                 else:
#                     request.session['user_role'] = 'user'
#                     messages.success(request, f'Welcome back, {user.username}!')
#                     return redirect('user_dashboard')
#             else:
#                 messages.error(request, 'Invalid username or password.')
#         else:
#             messages.error(request, 'Invalid username or password.')
#     else:
#         form = AuthenticationForm()

#     return render(request, 'registration/login.html', {'form': form})

def custom_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            # Secure role handling
            if user.is_staff:
                request.session['user_role'] = 'admin'
                messages.success(request, f'Welcome Admin {user.username}!')
                return redirect('admin_dashboard')
            else:
                request.session['user_role'] = 'user'
                messages.success(request, f'Welcome {user.username}!')
                return redirect('user_dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    else:
        form = AuthenticationForm()

    return render(request, 'registration/login.html', {'form': form})

class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/register.html'

    def form_valid(self, form):
        user = form.save()
        user.email = form.cleaned_data['email']
        user.save()
        messages.success(self.request, 'Registration successful! Please log in.')
        return super().form_valid(form)

def index(request):
    return render(request, 'index.html')

@login_required
def home(request):
    """Redirect users to their appropriate dashboard based on role"""
    if request.user.is_staff:
        request.session['user_role'] = 'admin'
        return redirect('admin_dashboard')
    request.session['user_role'] = 'user'
    return redirect('user_dashboard')

@login_required
@admin_required
def admin_dashboard(request):
    from donors.models import Donor
    from requests.models import BloodRequest
    from bloodinventory.models import BloodStock, BloodTransaction
    from bloodcamp.models import BloodCamp
    from django.utils import timezone
    from datetime import timedelta
    
    # Current time for display
    current_time = timezone.now()
    
    # Admin-specific statistics
    donors_count = Donor.objects.count()
    pending_requests = BloodRequest.objects.filter(status='pending').count()
    emergency_requests = BloodRequest.objects.filter(status='pending', emergency=True).count()
    fulfilled_requests = BloodRequest.objects.filter(status='fulfilled').count()
    total_stock = sum(stock.units_available for stock in BloodStock.objects.all())
    camps_count = BloodCamp.objects.count()
    
    # Critical alerts count (stock <= 5 units)
    critical_alerts = BloodStock.objects.filter(units_available__lte=5).count()
    
    # Fulfillment rate calculation (last 30 days)
    thirty_days_ago = current_time - timedelta(days=30)
    recent_requests = BloodRequest.objects.filter(request_date__gte=thirty_days_ago)
    total_recent = recent_requests.count()
    fulfilled_recent = recent_requests.filter(status='fulfilled').count()
    fulfillment_rate = round((fulfilled_recent / total_recent * 100) if total_recent > 0 else 0)
    
    # Recent pending requests for quick action
    recent_requests = BloodRequest.objects.filter(status='pending').order_by('-request_date')[:5]
    
    # Recent transactions (last 7 days)
    seven_days_ago = current_time - timedelta(days=7)
    recent_transactions = BloodTransaction.objects.filter(date__gte=seven_days_ago).order_by('-date')[:10]
    
    # Low stock alerts
    low_stock_alerts = BloodStock.objects.filter(units_available__lte=10)
    
    return render(request, 'admin_dashboard.html', {
        'current_time': current_time,
        'donors_count': donors_count,
        'pending_requests': pending_requests,
        'emergency_requests': emergency_requests,
        'fulfilled_requests': fulfilled_requests,
        'total_stock': total_stock,
        'camps_count': camps_count,
        'critical_alerts': critical_alerts,
        'fulfillment_rate': fulfillment_rate,
        'recent_requests': recent_requests,
        'recent_transactions': recent_transactions,
        'low_stock_alerts': low_stock_alerts,
    })

@login_required
def user_dashboard(request):
    from requests.models import BloodRequest
    from bloodinventory.models import BloodStock
    
    # User-specific data
    user_requests = BloodRequest.objects.filter(requester_email=request.user.email).order_by('-request_date')
    pending_user_requests = user_requests.filter(status='pending').count()
    fulfilled_user_requests = user_requests.filter(status='fulfilled').count()
    
    # Available blood types for quick reference
    available_stock = BloodStock.objects.filter(units_available__gt=0)
    
    return render(request, 'user_dashboard.html', {
        'user_requests': user_requests[:10],  # Show last 10 requests
        'pending_user_requests': pending_user_requests,
        'fulfilled_user_requests': fulfilled_user_requests,
        'available_stock': available_stock,
    })

def about(request):
    return render(request, 'about.html')

@login_required
@admin_required
def admin_notification(request):
    from .forms import NotificationForm
    from django.core.mail import send_mail
    if request.method == 'POST':
        form = NotificationForm(request.POST)
        if form.is_valid():
            send_mail(
                form.cleaned_data['subject'],
                form.cleaned_data['message'],
                settings.DEFAULT_FROM_EMAIL,
                [form.cleaned_data['recipient_email']],
                fail_silently=False,
            )
            messages.success(request, 'Notification sent successfully!')
            return redirect('admin_notification')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = NotificationForm()
    return render(request, 'bloodbank/notification_form.html', {'form': form})

@login_required
def dashboard(request):
    from donors.models import Donor
    from requests.models import BloodRequest
    from bloodinventory.models import BloodStock
    from bloodcamp.models import BloodCamp
    from bloodinventory.views import check_stock_alerts
    donors_count = Donor.objects.count()
    pending_requests = BloodRequest.objects.filter(status='pending').count()
    emergency_requests = BloodRequest.objects.filter(status='pending', emergency=True).count()
    camps_count = BloodCamp.objects.count()
    total_stock = sum(stock.units_available for stock in BloodStock.objects.all())
    stock_alerts = check_stock_alerts()
    critical_alerts_count = len([alert for alert in stock_alerts if alert['units_available'] <= 5])
    return render(request, 'dashboard.html', {
        'donors_count': donors_count,
        'pending_requests': pending_requests,
        'emergency_requests': emergency_requests,
        'camps_count': camps_count,
        'total_stock': total_stock,
        'stock_alerts_count': len(stock_alerts),
        'critical_alerts_count': critical_alerts_count,
    })

