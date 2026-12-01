from django.conf import settings
from django.utils.functional import SimpleLazyObject


def site_links(request):
    social = [
        ('Instagram', getattr(settings, 'INSTAGRAM_URL', ''), 'images/icon-instagram.png'),
        ('LinkedIn', getattr(settings, 'LINKEDIN_URL', ''), 'images/icon-linkedin.png'),
        ('Telegram', getattr(settings, 'TELEGRAM_URL', ''), ''),
    ]
    def code_enabled():
        from .models import AccessCode
        return AccessCode.objects.exclude(code_hash='').filter(pk=1).exists()

    return {
        'ADMIN_CODE_ENABLED': SimpleLazyObject(code_enabled),
        'WHATSAPP_CHANNEL_URL': getattr(settings, 'WHATSAPP_CHANNEL_URL', ''),
        'SOCIAL_LINKS': [
            {'name': name, 'url': url, 'icon': icon}
            for name, url, icon in social if url
        ],
    }
