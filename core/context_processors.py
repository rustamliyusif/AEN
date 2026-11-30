from django.conf import settings


def site_links(request):
    social = [
        ('Instagram', getattr(settings, 'INSTAGRAM_URL', '')),
        ('LinkedIn', getattr(settings, 'LINKEDIN_URL', '')),
        ('Telegram', getattr(settings, 'TELEGRAM_URL', '')),
    ]
    return {
        'WHATSAPP_CHANNEL_URL': getattr(settings, 'WHATSAPP_CHANNEL_URL', ''),
        'SOCIAL_LINKS': [(name, url) for name, url in social if url],
    }
