from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import LeadForm, StatusFilterForm
from .models import Lead


def lead_list(request):
    filter_form = StatusFilterForm(request.GET or None)
    leads = Lead.objects.all()
    current_status = ''

    if filter_form.is_valid():
        current_status = filter_form.cleaned_data.get('status') or ''
        if current_status:
            leads = leads.filter(status=current_status)

    counts = {
        'all': Lead.objects.count(),
        **{
            status: Lead.objects.filter(status=status).count()
            for status, _ in Lead.Status.choices
        },
    }

    return render(request, 'leads/lead_list.html', {
        'leads': leads,
        'filter_form': filter_form,
        'current_status': current_status,
        'status_choices': Lead.Status.choices,
        'counts': counts,
    })


def lead_create(request):
    if request.method == 'POST':
        form = LeadForm(request.POST)
        if form.is_valid():
            lead = form.save()
            messages.success(request, f'Заявка «{lead.name}» создана.')
            return redirect('leads:list')
    else:
        form = LeadForm()

    return render(request, 'leads/lead_form.html', {'form': form})


@require_POST
def lead_update_status(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    new_status = request.POST.get('status', '')
    valid_statuses = {choice for choice, _ in Lead.Status.choices}

    if new_status not in valid_statuses:
        messages.error(request, 'Некорректный статус.')
    elif lead.status != new_status:
        lead.status = new_status
        lead.save(update_fields=['status', 'updated_at'])
        messages.success(
            request,
            f'Статус заявки «{lead.name}»: {lead.get_status_display()}.',
        )

    redirect_to = request.POST.get('next') or request.GET.get('next')
    if redirect_to and redirect_to.startswith('/'):
        return redirect(redirect_to)
    return redirect('leads:list')
