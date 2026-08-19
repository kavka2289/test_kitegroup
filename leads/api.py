import json
from functools import wraps

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .forms import LeadForm
from .models import Lead


def serialize_lead(lead):
    return {
        'id': lead.pk,
        'name': lead.name,
        'phone': lead.phone,
        'comment': lead.comment,
        'source': lead.source,
        'source_label': lead.get_source_display(),
        'status': lead.status,
        'status_label': lead.get_status_display(),
        'created_at': lead.created_at.isoformat(),
        'updated_at': lead.updated_at.isoformat(),
    }


def require_api_key(view):
    """Простая проверка общего ключа для внешней CRM.

    Для продакшена обычно делают отдельные ключи на партнёра,
    ротацию и аудит запросов — здесь достаточно одного заголовка.
    """

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        given = request.headers.get('X-API-Key', '')
        expected = settings.CRM_API_KEY
        if not expected or given != expected:
            return JsonResponse(
                {'detail': 'Нужен заголовок X-API-Key с ключом интеграции.'},
                status=401,
            )
        return view(request, *args, **kwargs)

    return wrapper


@csrf_exempt
@require_api_key
@require_http_methods(['GET', 'POST'])
def crm_leads(request):
    """Один контракт для CRM: GET — список, POST — создание заявки."""
    if request.method == 'GET':
        return _list_leads(request)
    return _create_lead(request)


def _list_leads(request):
    leads = Lead.objects.all()
    status = request.GET.get('status', '').strip()
    if status:
        if status not in Lead.Status.values:
            return JsonResponse(
                {
                    'detail': 'Некорректный статус.',
                    'allowed': list(Lead.Status.values),
                },
                status=400,
            )
        leads = leads.filter(status=status)

    items = [serialize_lead(lead) for lead in leads]
    return JsonResponse({'count': len(items), 'results': items})


def _create_lead(request):
    try:
        payload = json.loads(request.body or '{}')
    except json.JSONDecodeError:
        return JsonResponse({'detail': 'Ожидается JSON.'}, status=400)

    if not isinstance(payload, dict):
        return JsonResponse({'detail': 'Ожидается объект JSON.'}, status=400)

    data = {
        'name': payload.get('name', ''),
        'phone': payload.get('phone', ''),
        'comment': payload.get('comment', ''),
        'source': payload.get('source') or Lead.Source.CRM,
    }
    form = LeadForm(data)
    if not form.is_valid():
        return JsonResponse({'detail': 'Ошибка валидации.', 'errors': form.errors}, status=400)

    lead = form.save()
    return JsonResponse(serialize_lead(lead), status=201)
