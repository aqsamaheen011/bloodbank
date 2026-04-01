from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import BloodCamp
from .forms import BloodCampForm
from requests.views import admin_required

def camp_list(request):
    camps = BloodCamp.objects.all()
    return render(request, 'bloodcamp/camp_list.html', {'camps': camps})

def camp_detail(request, pk):
    camp = get_object_or_404(BloodCamp, pk=pk)
    return render(request, 'bloodcamp/camp_detail.html', {'camp': camp})

@login_required
@admin_required
def camp_create(request):
    if request.method == 'POST':
        form = BloodCampForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Blood camp created successfully!')
            return redirect('bloodcamp:camp_list')
    else:
        form = BloodCampForm()
    return render(request, 'bloodcamp/camp_form.html', {'form': form, 'title': 'Add Blood Camp'})

@login_required
@admin_required
def camp_update(request, pk):
    camp = get_object_or_404(BloodCamp, pk=pk)
    if request.method == 'POST':
        form = BloodCampForm(request.POST, instance=camp)
        if form.is_valid():
            form.save()
            messages.success(request, 'Blood camp updated successfully!')
            return redirect('bloodcamp:camp_list')
    else:
        form = BloodCampForm(instance=camp)
    return render(request, 'bloodcamp/camp_form.html', {'form': form, 'title': 'Edit Blood Camp'})

@login_required
@admin_required
def camp_delete(request, pk):
    camp = get_object_or_404(BloodCamp, pk=pk)
    if request.method == 'POST':
        camp.delete()
        messages.success(request, 'Blood camp deleted successfully!')
        return redirect('bloodcamp:camp_list')
    return render(request, 'bloodcamp/camp_confirm_delete.html', {'camp': camp})

