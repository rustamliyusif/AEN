from django.conf import settings


def site_links(request):
    social = [
        ('Instagram', getattr(settings, 'INSTAGRAM_URL', ''), 'images/icon-instagram.png'),
        ('LinkedIn', getattr(settings, 'LINKEDIN_URL', ''), 'images/icon-linkedin.png'),
        ('Telegram', getattr(settings, 'TELEGRAM_URL', ''), ''),
    ]
    return {
        'ADMIN_SIGNUP_ENABLED': bool(getattr(settings, 'ADMIN_INVITE_CODE', '')),
        'WHATSAPP_CHANNEL_URL': getattr(settings, 'WHATSAPP_CHANNEL_URL', ''),
        'SOCIAL_LINKS': [
            {'name': name, 'url': url, 'icon': icon}
            for name, url, icon in social if url
        ],
    }
