from datetime import datetime, timedelta, timezone

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from luzmo.luzmo import Luzmo


def _iso_expiry(minutes: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(minutes=minutes)).strftime(
        '%Y-%m-%dT%H:%M:%S.%fZ'
    )


def _app_server(api_host: str) -> str:
    return api_host.replace('://api.', '://app.', 1) if '://api.' in api_host else api_host


@require_GET
def embed_token(request):
    if not (settings.LUZMO_API_KEY and settings.LUZMO_API_TOKEN):
        return JsonResponse(
            {'error': 'Server missing LUZMO_API_KEY / LUZMO_API_TOKEN'},
            status=500,
        )

    client = Luzmo(
        settings.LUZMO_API_KEY,
        settings.LUZMO_API_TOKEN,
        settings.LUZMO_API_HOST.rstrip('/'),
    )

    properties = {
        'type': 'embed',
        'expiry': _iso_expiry(minutes=10),
        'inactivity_interval': 600,
        'username': 'quentinroland12@gmail.com',
        'name': 'Quentin Roland',
        'email': 'quentinroland12@gmail.com',
        'access': {
            'dashboards': [
                {'id': settings.LUZMO_DASHBOARD_ID, 'rights': 'use'},
            ],
            'datasets': [
                {'id': dsid, 'rights': 'use'} for dsid in settings.LUZMO_DATASET_IDS
            ],
        },
    }

    try:
        data = client.create('authorization', properties)
    except Exception as exc:
        return JsonResponse({'error': f'Luzmo authorization failed: {exc}'}, status=502)

    return JsonResponse({
        'authKey': data.get('id'),
        'authToken': data.get('token'),
        'dashboardId': settings.LUZMO_DASHBOARD_ID,
        'apiHost': settings.LUZMO_API_HOST,
        'appServer': _app_server(settings.LUZMO_API_HOST),
    })
