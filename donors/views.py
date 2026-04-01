from django.shortcuts import render, get_object_or_404, redirect
from .models import Donor, Donation
from .forms import DonorForm

def donor_list(request):
    donors = Donor.objects.all()
    return render(request, 'donors/donor_list.html', {'donors': donors})

def donor_detail(request, pk):
    donor = get_object_or_404(Donor, pk=pk)
    return render(request, 'donors/donor_detail.html', {'donor': donor})

def donor_create(request):
    if request.method == 'POST':
        form = DonorForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('donors:donor_list')
    else:
        form = DonorForm()
    return render(request, 'donors/donor_form.html', {'form': form})

def donor_update(request, pk):
    donor = get_object_or_404(Donor, pk=pk)
    if request.method == 'POST':
        form = DonorForm(request.POST, instance=donor)
        if form.is_valid():
            form.save()
            return redirect('donors:donor_list')
    else:
        form = DonorForm(instance=donor)
    return render(request, 'donors/donor_form.html', {'form': form})

def donor_delete(request, pk):
    donor = get_object_or_404(Donor, pk=pk)
    if request.method == 'POST':
        donor.delete()
        return redirect('donors:donor_list')
    return render(request, 'donors/donor_confirm_delete.html', {'donor': donor})

def search_donors(request):
    query = request.GET.get('q')
    blood_type = request.GET.get('blood_type')
    donors = Donor.objects.all()
    if query:
        donors = donors.filter(name__icontains=query)
    if blood_type:
        donors = donors.filter(blood_type=blood_type)
    return render(request, 'donors/donor_list.html', {'donors': donors, 'query': query, 'blood_type': blood_type})
